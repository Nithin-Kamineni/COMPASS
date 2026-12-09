// [C5 PimWeave] Code generator for checking the PIMWeave analytical cost model (session C5, P7b).
//
// Input: one OptiPIM descriptor block (conv2d / gemm) written by GA-Mapping/tools/ramulator_trace.py
// for ONE processing element (PE = one 256x256 mat): the first parallel block has bound 1 (PE 0),
// the temporal block holds the passes (L3) and the in-column steps (L0), the last parallel block the
// columns of the PE (L1). Index strides come from "Stride_<D>" lines (the genome's loop order), so the
// data each column touches at each step is enumerated by OptiPIM's own layout code, independently of
// the analytical counts. Extra keys: "PEs: <number of PEs of the layer>".
//
// What is simulated: channel 0 of the chip with all of its banks. PEs fill DRAM rows first
// (`pes_per_row` PEs side by side in one row; a PE = `lanes_per_pe` bitlines = one column of `dq`
// bits when dq = 256), rows go round-robin over n_ch = min(chip_channels, rows) channels and over the
// banks of a channel; a bank's rows beyond the first are later waves, executed one after the other in
// the same subarray (no subarray-level parallelism, Decision A-3). Every PE runs the same command at the same time (lockstep, D19), so all channels behave like
// channel 0 and energy counts are multiplied by n_ch outside the simulator.
//
// Commands (all through the controller's priority buffer, so each bank keeps program order):
//   host -> bank buffer   : WR bursts of dq bits to a buffer row (unique bits of the tensor / n_ch)
//   buffer -> PE rows     : BKWR, one per PE per bit-row of every new value in the PE's columns
//   compute               : one BKRD per row-wide AAP (OptiPIM's emulation: alternating rows, so every
//                           operation pays PRE + ACT + SASEL); `mul_aaps` per multiply and `add_aaps`
//                           per accumulation (SIMDRAM Table 5 counts, the same as the analytical model)
//   PE rows -> host       : RD, one per PE per bit-row of every finished output
//
// phase = "load": the one-time host transfer of the unique inputs and (weight_load = true) the weight
//                 load (host WR of unique weights + BKWR of every stored copy), D27 baselines.
// phase = "io":    every input copy (BKWR) and output read (RD) of the layer, in step order (waves
//                 thinned only above inst_budget).
// phase = "compute": the AAP stream; whole steps (and, if one step is too large, waves) are sampled
//                 to stay under inst_budget; the op-count scale is printed and applied outside.
// Printed statistics start with "PW " (parsed by tools/ramulator_check.py).

#include <unordered_set>
#include <cmath>

#include "simdram.h"

using namespace Ramulator;

namespace PIM {

class PimWeaveCodeGen final : public IPimCodeGen, public Implementation {
  RAMULATOR_REGISTER_IMPLEMENTATION(IPimCodeGen, PimWeaveCodeGen, "PimWeave", "CodeGen for checking the PIMWeave cost model.")

  private:
    std::string m_phase;
    std::string m_host_map;
    // compute_mode = "all_bank": one row command drives the same row in every bank of the channel
    // (HBM-PIM's all-bank mode, Lee et al. ISCA'21 Sec. III-B), so the AAP stream is issued once per
    // channel (bank 0 stands for all banks; energy is multiplied by the banks active in each wave).
    // "per_bank": every bank gets its own PRE/ACT/SASEL/BKRD, which the channel's single command bus
    // serialises (C5-4b sensitivity).
    std::string m_compute_mode;
    bool m_weight_load;
    int m_chip_channels, m_mul_aaps, m_add_aaps, m_lanes_per_pe;
    long m_inst_budget;
    long m_n_pe = 1;
    bool m_depthwise = false;

    // physical placement in channel 0
    int m_banks = 1, m_pes_per_row = 1, m_n_ch = 1, m_rows_sub = 512, m_buf_sub = 0;
    long m_pes_ch = 1;
    std::vector<long> m_slots;   // PEs per bank
    std::vector<int> m_waves;    // waves per bank
    int m_max_waves = 1;

    AddrVec_t bank_addr(int b, int sub, int row, int col) {
      AddrVec_t a(m_dram->m_levels.size(), 0);
      int n_pch = m_dram->m_organization.count[m_dram->m_levels("pseudochannel")];
      int n_bg = m_dram->m_organization.count[m_dram->m_levels("bankgroup")];
      a[m_dram->m_levels("channel")] = 0;
      a[m_dram->m_levels("pseudochannel")] = b % n_pch;
      a[m_dram->m_levels("bankgroup")] = (b / n_pch) % n_bg;
      a[m_dram->m_levels("bank")] = b / (n_pch * n_bg);
      a[m_dram->m_levels("subarray")] = sub;
      a[m_dram->m_levels("row")] = row % m_rows_sub;
      a[m_dram->m_levels("column")] = col;
      return a;
    }

    // PEs of bank b in wave w
    long m_rows_ch = 1, m_last_row_pes = 1;
    long pes_in(int b, int w) {
      long k = (long)w * m_banks + b;               // row k of channel 0 -> bank k mod banks, wave k / banks
      if (k >= m_rows_ch) return 0;
      return (k == m_rows_ch - 1) ? m_last_row_pes : m_pes_per_row;
    }

    // one BKWR (to_host = false) or RD (to_host = true) per PE for each of `bitrows` bit-rows
    long emit_rows(std::vector<Trace>& ins, int bitrows, int row_base, bool to_host, int w_lo, int w_step, bool emit) {
      long n = 0;
      for (int bit = 0; bit < bitrows; bit++) {
        for (int w = w_lo; w < m_max_waves; w += w_step) {
          long kmax = 0;
          for (int b = 0; b < m_banks; b++) kmax = std::max(kmax, pes_in(b, w));
          for (long k = 0; k < kmax; k++) {
            for (int b = 0; b < m_banks; b++) {
              if (k >= pes_in(b, w)) continue;
              n++;
              if (emit) ins.push_back({to_host ? "priority-read" : "bank-write",
                                        bank_addr(b, 0, row_base + w * 64 + bit, (int)k)});
            }
          }
        }
      }
      return n;
    }

    long emit_compute(std::vector<Trace>& ins, int ops, int w_lo, int w_step, bool emit) {
      long n = 0;
      int D = m_dram->m_organization.m_pe_bits;
      int nb = (m_compute_mode == "all_bank") ? 1 : m_banks;
      for (int w = w_lo; w < m_max_waves; w += w_step) {
        for (int op = 0; op < ops; op++) {
          for (int b = 0; b < nb; b++) {
            if (w >= m_waves[b]) continue;
            n++;
            if (emit) ins.push_back({"bank-read", bank_addr(b, 0, w * 64 + 32 + (op % D), 0)});
          }
        }
      }
      return n;
    }

    // Host bursts of a tensor. host_map = "interleave": burst k goes to the buffer row of bank
    // k mod banks (every burst a row hit, banks in turn; the analytical model's bandwidth-only
    // view). host_map = "ChRaBaRoCo": burst k is the k-th 256-bit word of the tensor's region in
    // channel 0 and is placed by Ramulator's default address mapping (column, then row, then bank;
    // no rank level): 32 bursts fill a row, the next row is in the same bank. host_map =
    // "RoBaRaCoCh": Ramulator's bank-interleaving mapping (C5 default, knob ramulator.host_map).
    long m_host_base = 0;
    long emit_host_writes(std::vector<Trace>& ins, long count, long keep_every, bool emit) {
      long n = 0;
      int ncol = m_dram->m_organization.count[m_dram->m_levels("column")];
      int nsub = m_dram->m_organization.count[m_dram->m_levels("subarray")];
      long rows_bank = (long)nsub * m_rows_sub;
      for (long k = 0; k < count; k++) {
        if (k % keep_every) continue;
        n++;
        if (!emit) continue;
        if (m_host_map == "interleave") {
          int b = (int)(k % m_banks);
          ins.push_back({"priority-write", bank_addr(b, m_buf_sub, 0, (int)((k / m_banks) % ncol))});
        } else if (m_host_map == "RoBaRaCoCh") {
          // Ramulator's bank-interleaving mapping (row bits on top, bank bits low): burst k goes
          // to bank k mod banks, then the next column; a row switch only every banks x 32 bursts
          long w = m_host_base + k;
          int b = (int)(w % m_banks);
          int col = (int)((w / m_banks) % ncol);
          long r = (w / m_banks / ncol) % rows_bank;
          AddrVec_t a = bank_addr(b, (int)(r / m_rows_sub), 0, col);
          a[m_dram->m_levels("row")] = (int)(r % m_rows_sub);
          ins.push_back({"priority-write", a});
        } else {
          long w = m_host_base + k;
          int col = (int)(w % ncol);
          long r = (w / ncol) % rows_bank;
          int b = (int)((w / ncol / rows_bank) % m_banks);
          AddrVec_t a = bank_addr(b, (int)(r / m_rows_sub), 0, col);
          a[m_dram->m_levels("row")] = (int)(r % m_rows_sub);
          ins.push_back({"priority-write", a});
        }
      }
      m_host_base += count;
      return n;
    }

  public:
    void init() override {
      m_phase = param<std::string>("phase").default_val("compute");
      if (m_phase != "load" && m_phase != "io" && m_phase != "compute")
        throw ConfigurationError("PimWeave phase must be load, io or compute");
      m_host_map = param<std::string>("host_map").default_val("interleave");
      m_compute_mode = param<std::string>("compute_mode").default_val("per_bank");
      if (m_compute_mode != "per_bank" && m_compute_mode != "all_bank")
        throw ConfigurationError("PimWeave compute_mode must be per_bank or all_bank");
      if (m_host_map != "interleave" && m_host_map != "ChRaBaRoCo" && m_host_map != "RoBaRaCoCh")
        throw ConfigurationError("PimWeave host_map must be RoBaRaCoCh, ChRaBaRoCo or interleave");
      m_weight_load = param<bool>("weight_load").default_val(false);
      m_chip_channels = param<int>("chip_channels").default_val(8);
      m_mul_aaps = param<int>("mul_aaps").required();
      m_add_aaps = param<int>("add_aaps").required();
      m_lanes_per_pe = param<int>("lanes_per_pe").default_val(256);
      m_inst_budget = param<long>("inst_budget").default_val(4000000);
      m_alloc_method = "pimweave";
      m_bank_buffer = true;
      m_sim_timesteps = -1;
      m_single_bank_opt = true;   // infer the columns of PE 0 only
    }

    void setup(IFrontEnd* frontend, IMemorySystem* memory_system) override {
      IPimCodeGen::setup(frontend, memory_system);
    }

    void codegen(Layout* layout, std::vector<Trace>& ins) override {
      auto& org = m_dram->m_organization;
      int D = org.m_pe_bits;
      int dq = org.dq;
      m_banks = org.count[m_dram->m_levels("pseudochannel")] * org.count[m_dram->m_levels("bankgroup")]
              * org.count[m_dram->m_levels("bank")];
      int ncol = org.count[m_dram->m_levels("column")];
      m_rows_sub = org.count[m_dram->m_levels("row")];
      m_buf_sub = org.count[m_dram->m_levels("subarray")] - 1;
      if (dq != m_lanes_per_pe) throw ConfigurationError("PimWeave needs dq == lanes_per_pe (one column = one PE)");
      m_pes_per_row = ncol;
      if (layout->m_spatial_banks != 1) throw ConfigurationError("PimWeave expects the PE block bound to be 1 (PE 0)");

      long col_pe = layout->m_spatial_cols;
      long T = layout->m_sequential_steps;
      // Placement: PEs fill DRAM rows first (32 per 1 KB row, so a row-wide AAP drives only used
      // mats except in the layer's last row), rows go round-robin over the channels, and the rows
      // of a channel over its banks; a bank's rows beyond the first are sequential waves (A-3).
      long rows_total = (m_n_pe + m_pes_per_row - 1) / m_pes_per_row;
      m_n_ch = (int)std::min<long>(m_chip_channels, rows_total);
      m_rows_ch = (rows_total + m_n_ch - 1) / m_n_ch;          // channel 0 holds rows 0, n_ch, 2 n_ch, ...
      bool last_in_ch0 = ((rows_total - 1) % m_n_ch) == 0;
      long last_pes = m_n_pe - (rows_total - 1) * m_pes_per_row;
      m_last_row_pes = last_in_ch0 ? last_pes : m_pes_per_row;
      m_pes_ch = (m_rows_ch - 1) * m_pes_per_row + m_last_row_pes;
      m_slots.assign(m_banks, 0);
      m_waves.assign(m_banks, 0);
      m_max_waves = 0;
      for (long k = 0; k < m_rows_ch; k++) {
        int b = (int)(k % m_banks);
        m_slots[b] += (k == m_rows_ch - 1) ? m_last_row_pes : m_pes_per_row;
        m_waves[b]++;
      }
      for (int b = 0; b < m_banks; b++) m_max_waves = std::max(m_max_waves, m_waves[b]);
      std::cout << "PW rows_total " << rows_total << "\nPW rows_ch " << m_rows_ch << std::endl;

      // ---- counting pass over every step: which data are new in the PE's columns -------------
      int nt = layout->n_tensors, ot = layout->m_output_tensor, wt = layout->m_weight_tensor;
      int it = -1;
      for (int i = 0; i < nt; i++) if (i != ot && i != wt) it = i;
      std::vector<std::vector<std::unordered_set<long>>> seen(nt, std::vector<std::unordered_set<long>>(col_pe));
      std::vector<uint8_t> in_new(T, 0), out_new(T, 0), acc(T, 0);
      long acc_cols = 0, mults = 0;
      for (long tid = 0; tid < T; tid++) {
        layout->infer_layout((int)tid);
        layout->m_bank_tensor_idx.assign(layout->m_bank_tensor_idx.size(),
                                         std::vector<std::unordered_map<int, int>>(nt));  // not used here; bound memory
        for (long c = 0; c < col_pe; c++) {
          for (int i = 0; i < nt; i++) {
            long h = layout->m_pim_tensors[i][c][0].get_hash(layout->m_bounds[i]);
            bool fresh = seen[i][c].insert(h).second;
            if (i == it && fresh) in_new[tid] = 1;
            if (i == ot) { if (fresh) out_new[tid] = 1; else { acc[tid] = 1; acc_cols++; } }
          }
          mults++;
        }
      }
      auto colstat = [&](int i, long& mx, long& sum) {
        mx = 0; sum = 0;
        for (long c = 0; c < col_pe; c++) { mx = std::max<long>(mx, seen[i][c].size()); sum += seen[i][c].size(); }
      };
      long in_mx, in_sum, w_mx, w_sum, o_mx, o_sum;
      colstat(it, in_mx, in_sum); colstat(wt, w_mx, w_sum); colstat(ot, o_mx, o_sum);
      long in_events = 0, out_events = 0, acc_steps = 0;
      std::vector<uint8_t> out_done(T, 0);
      for (long t = 0; t < T; t++) {
        in_events += in_new[t];
        acc_steps += acc[t];
        out_done[t] = (t == T - 1) || out_new[t + 1];
        out_events += out_done[t];
      }

      // unique tensor sizes (values), from the problem
      long uniq_in = 0, uniq_w = 0, uniq_out = 0;
      if (layout->m_kernel == "conv") {
        auto* cl = static_cast<ConvLayout*>(layout);
        auto& p = cl->m_problem_dims;  // N K P Q C R S
        long H = (long)(p[2] - 1) * cl->m_Wstride + (long)(p[5] - 1) * cl->m_Wdialation + 1;
        long W = (long)(p[3] - 1) * cl->m_Hstride + (long)(p[6] - 1) * cl->m_Hdialation + 1;
        uniq_in = (long)p[0] * (m_depthwise ? p[1] : p[4]) * H * W;
        uniq_w = (long)p[1] * p[4] * p[5] * p[6];
        uniq_out = (long)p[0] * p[1] * p[2] * p[3];
      } else {
        auto* gl = static_cast<GemmLayout*>(layout);
        auto& p = gl->m_problem_dims;  // N H P Q R
        uniq_in = (long)p[0] * p[1] * p[2] * p[3];
        uniq_w = (long)p[0] * p[1] * p[3] * p[4];
        uniq_out = (long)p[0] * p[1] * p[2] * p[4];
      }
      long host_in = (uniq_in * D / m_n_ch + dq - 1) / dq;
      long host_w = (uniq_w * D / m_n_ch + dq - 1) / dq;

      std::cout << "PW n_pe " << m_n_pe << "\nPW col_pe " << col_pe << "\nPW total_steps " << T
                << "\nPW n_ch " << m_n_ch << "\nPW pes_ch " << m_pes_ch << "\nPW banks " << m_banks
                << "\nPW pes_per_row " << m_pes_per_row << "\nPW max_waves " << m_max_waves
                << "\nPW in_col_max " << in_mx << "\nPW in_col_sum " << in_sum
                << "\nPW fil_col_max " << w_mx << "\nPW fil_col_sum " << w_sum
                << "\nPW out_col_max " << o_mx << "\nPW out_col_sum " << o_sum
                << "\nPW mults_col_sum " << mults << "\nPW acc_col_sum " << acc_cols
                << "\nPW in_events " << in_events << "\nPW out_events " << out_events << "\nPW acc_steps " << acc_steps
                << "\nPW uniq_in " << uniq_in << "\nPW uniq_w " << uniq_w << "\nPW uniq_out " << uniq_out
                << "\nPW host_wr_in " << host_in << "\nPW host_wr_w " << host_w << std::endl;

      if (m_phase == "load") {
        long n_bk = m_weight_load ? emit_rows(ins, (int)(w_mx * D), 0, false, 0, 1, false) : 0;
        long total = host_in + (m_weight_load ? host_w : 0) + n_bk;
        long f = std::max<long>(1, (total + m_inst_budget - 1) / m_inst_budget);
        // thin the weight copies by whole waves (keeps the bank interleaving), and the host bursts by
        // the same ratio, so the kept stream has the same mix as the full one
        int wstep = (int)std::min<long>(f, std::max(1, m_max_waves));
        long waves_kept = 0;
        for (int w = 0; w < m_max_waves; w += wstep) waves_kept++;
        // same kept fraction for host bursts and weight copies, so one scale fits the mix (the kept
        // stream may exceed inst_budget when f > waves; the budget is a guide, not a limit)
        long fh = (f == 1) ? 1 : std::max<long>(1, std::lround((double)m_max_waves / std::max<long>(1, waves_kept)));
        long kept = emit_host_writes(ins, host_in, fh, true);
        long nb = 0;
        if (m_weight_load) {
          kept += emit_host_writes(ins, host_w, fh, true);
          nb = emit_rows(ins, (int)(w_mx * D), 0, false, 0, wstep, true);
          kept += nb;
        }
        std::cout << "PW load_bkwr_total " << n_bk << "\nPW load_bkwr_sim " << nb << "\nPW load_wave_step " << wstep
                  << "\nPW load_host_step " << fh << "\nPW load_total " << total << "\nPW load_sim " << kept
                  << "\nPW load_scale " << (double)total / std::max<long>(1, kept) << std::endl;
        return;
      }

      // ---- io phase: every input-copy and output-read event of the layer (not sampled by step:
      // events are irregular, so step sampling would miss or over-count them); whole waves are
      // thinned only if the events alone exceed the budget ----------------------------------------
      if (m_phase == "io") {
        long ev_rows = (in_events + out_events) * (long)D * m_pes_ch;
        int wave_step = (int)std::min<long>(std::max(1, m_max_waves), std::max<long>(1, (ev_rows + m_inst_budget - 1) / m_inst_budget));
        long waves_sim = 0;
        for (int w = 0; w < m_max_waves; w += wave_step) waves_sim++;
        long cnt_bkwr = 0, cnt_rd = 0;
        for (long tid = 0; tid < T; tid++) {
          if (in_new[tid]) cnt_bkwr += emit_rows(ins, D, 128, false, 0, wave_step, true);
          if (out_done[tid]) cnt_rd += emit_rows(ins, D, 192, true, 0, wave_step, true);
        }
        double scale = ev_rows ? (double)ev_rows / std::max<long>(1, cnt_bkwr + cnt_rd) : 1.0;
        std::cout << "PW io_wave_step " << wave_step << "\nPW io_waves_sim " << waves_sim
                  << "\nPW sim_bkwr " << cnt_bkwr << "\nPW sim_rd " << cnt_rd << "\nPW io_rows_total " << ev_rows
                  << "\nPW io_scale " << scale << std::endl;
        return;
      }

      // ---- compute phase: the AAP stream of every step; whole steps are sampled (every step runs
      // the same multiply, plus the add when it accumulates), and whole waves if one step is too big
      long waves_total = 0;
      for (int b = 0; b < m_banks; b++) waves_total += m_waves[b];
      long per_step = ((long)m_mul_aaps + m_add_aaps) * ((m_compute_mode == "all_bank") ? m_max_waves : waves_total);
      long step_stride = 1;
      int wave_step = 1;
      if (per_step > m_inst_budget) {
        step_stride = T;
        wave_step = (int)std::min<long>(m_max_waves, (per_step + m_inst_budget - 1) / m_inst_budget);
      } else {
        long steps_fit = std::max<long>(1, m_inst_budget / per_step);
        step_stride = std::max<long>(1, (T + steps_fit - 1) / steps_fit);
      }
      // exact op total, so the scale is ops (not steps): accumulating steps carry add_aaps more
      long ops_total = 0;
      for (long t = 0; t < T; t++) ops_total += (long)m_mul_aaps + (acc[t] ? m_add_aaps : 0);
      bool all_bank = (m_compute_mode == "all_bank");
      long issue_waves = all_bank ? m_max_waves : waves_total;      // bank 0 has the most waves
      ops_total *= issue_waves;
      long sim_steps = 0, cnt_bkrd = 0, waves_sim = 0;
      for (int w = 0; w < m_max_waves; w += wave_step) waves_sim++;
      for (long tid = 0; tid < T; tid += step_stride) {
        sim_steps++;
        cnt_bkrd += emit_compute(ins, m_mul_aaps + (acc[tid] ? m_add_aaps : 0), 0, wave_step, true);
      }
      double scale = (double)ops_total / std::max<long>(1, cnt_bkrd);
      std::cout << "PW step_stride " << step_stride << "\nPW sim_steps " << sim_steps
                << "\nPW wave_step " << wave_step << "\nPW waves_sim " << waves_sim
                << "\nPW sim_bkrd " << cnt_bkrd << "\nPW bkrd_total " << ops_total
                << "\nPW step_scale " << scale
                << "\nPW compute_mode " << m_compute_mode
                << "\nPW compute_bank_mult " << (all_bank ? (double)waves_total / std::max(1, m_max_waves) : 1.0) << std::endl;
    }

    void codegen_kernel(std::vector<std::vector<std::string>> tokens_list, std::vector<Trace>& instructions) override {
      std::string kernel_string = tokens_list[0][0];
      for (auto& tk : tokens_list) {
        if (tk.size() >= 2 && tk[0].rfind("PEs", 0) == 0) m_n_pe = std::stol(tk[1]);
        if (tk.size() >= 2 && tk[0].rfind("Depthwise", 0) == 0) m_depthwise = std::stoi(tk[1]) != 0;
      }
      Layout* kernel_layout = nullptr;
      if (kernel_string == "conv2d") kernel_layout = IPimCodeGen::codegen_conv2d(tokens_list);
      else if (kernel_string == "gemm") kernel_layout = IPimCodeGen::codegen_gemm(tokens_list);
      else throw ConfigurationError("PimWeave: unknown kernel {}", kernel_string);
      codegen(kernel_layout, instructions);
      delete kernel_layout;
    }
};

}       // namespace PIM
