"""
The single cost model of the mapper (rev1, P1/P3). Every mapper, baseline converter,
ablation script and simulator reads energy and latency from here.

Units: energy in pJ, time in ns, sizes in bits.

Quantities follow the paper (Sec. "Modeling of AI to PIM hardware mapping"); a mapping is a
divisor triple (L2, L1, L0) per loop bound plus, for convolutions, one loop-order index per
P, Q, R, S (comb 0..5, ``coefficients.comb_vectors``):

    N_PE        = prod L2          (PEs = 256x256 arrays used)
    N_PE^col    = prod L1          (columns used per PE)
    N_col^out   = N0 P0 Q0 K0      N_col^filt = K0 R0 S0 C0      N_col^in = N0 f(P,R,Q,S) C0
    N_mult      = prod L0          N_red = N_col^out (R0 S0 C0 - 1)      (per column; all
                                   columns of a PE execute them in lockstep, bit-serial SIMD)
    f(P,R,Q,S)  = tau_PR tau_QS    (Appendix A: input reuse, stride and dilation included)

Weight-stationary passes (option B, D20, Phase P3b). The weight-free dimensions (``pass_dims``:
N, P, Q of a convolution; K, P of a GEMM) may carry a fourth factor L3, the outermost level, as
the 4-tuple (L2, L1, L0, L3). T = prod L3 is the number of passes: one group of N_PE PEs keeps
its weights and processes T groups of outputs one after another, overwriting only its input and
output rows. L3 slices the PE index of the layout with L2' = L3 x L2: the data layout is that of
the T = 1 mapping (L2 L3, L1, L0) with the same loop orders, and pass t runs PEs
t*L2 .. (t+1)*L2 - 1 of it on the same physical PEs. Because only N, P, Q (weight-free) are
sliced, every pass needs the same weights. So per column everything above holds unchanged
(rows, columns, N_mult, N_red; f uses the level-0 step of the (L2 L3, L1, L0) layout), and
    N_in = T N_PE N_PE^col N_col^in D,   N_out = T N_PE N_PE^col N_col^out D   (same totals)
    N_filt = N_PE N_PE^col N_col^filt D                                         (T times fewer)
    compute energy x T,  t_compute = T x (one pass, in waves of concurrent PEs)
With L3 = 1 (or plain triples) every quantity is today's, bit for bit.

Depthwise convolutions (``depthwise=True``, problem [N, C, P, Q, 1, R, S]): each output channel
reads its own input channel, so N_col^in also scales with K0. GEMM (problem [N, K=1, P, Q, R]:
out[n,p,r] = sum_q A[n,p,q] B[n,q,r]) has no spatial reuse.

Energy per inference (weights stay resident in the arrays):
    e_in    input activations into the PEs (replicated copies; with the bank/tile input buffer,
            unique bits cross the host link once and copies are made inside the bank)
    e_out   outputs (all column partial sums) out of the PEs to the host
    e_mul, e_red   PE-wide bit-serial multiply / add sequences
    e_intra in-memory moves between PEs (0 for mappings produced in this model; filled in by
            converters of bank-level mappings, e.g. OptiPIM)
    e_act_operand  the second GEMM operand when both operands are activations (D12)
Reported separately (D5):
    e_filt_once    one-time load of the layer's weights (all replicated copies)
"""
from __future__ import annotations

import json
import os
import math
from dataclasses import dataclass, asdict, field
from typing import Dict, Optional, Sequence, Tuple

# ------------------------------------------------------------------------- #
# Hardware                                                                   #
# ------------------------------------------------------------------------- #


@dataclass(frozen=True)
class Hardware:
    substrate: str               # "magic" | "majority" (SIM-DRAM)
    data_width: int              # bits per value (16)
    num_row: int                 # rows per PE usable for data (physical rows - scheduler reserve)
    num_col: int                 # columns (SIMD lanes) per PE
    num_channels: int
    banks_per_channel: int
    pes_per_bank: int            # 256x256 arrays per bank (DRAM mats / ReRAM crossbars)
    concurrent_pes_per_bank: int # PEs of one bank that can execute a row command at the same time
    e_mul: float                 # pJ per 16-bit multiply in ONE column (lane) = mul_as_adds x e_add
    e_add: float                 # pJ per 16-bit add in ONE column (lane); sources in dram.sources.md
    l_mul: float                 # ns per multiply sequence (all lanes in lockstep)
    l_add: float                 # ns per add sequence
    e_host_bit: float            # E_data, pJ/bit host <-> memory: 3.97, whole HBM2 access [O'Connor et al., MICRO 2017, Sec. 1, https://research.nvidia.com/sites/default/files/pubs/2017-10_Fine-Grained-DRAM%3A-Energy-Efficient/oconnor_and_chatterjee.micro2017.pdf]
    e_local_bit: float           # pJ/bit bank buffer <-> PE (the bank-internal part of E_data)
    e_array_write_bit: float     # pJ/bit to write a value into a PE row (ReRAM SET/RESET, DRAM write)
    ch_bw: float                 # bits/ns per channel
    input_buffer: bool = False   # D6: one input buffer per bank (DRAM) / tile (ReRAM)
    # Lanes charged per PE-wide operation: False = every column of the PE (DRAM: an activation
    # charges every bitline of the row); True = only the columns the mapping uses (ReRAM MAGIC:
    # only the cells that perform the gate switch).
    compute_per_active_column: bool = False
    # bits/ns at which ONE bank (DRAM) / tile (ReRAM) writes weight copies from its buffer into
    # its arrays (layer-group reload, P3b A2-6; dram.json substrates.*.arrayWrite). None = not
    # modelled (only hand-built test hardware).
    array_write_bw_per_bank: Optional[float] = None
    # Banks that write a baseline layer's weight copies before it runs (D27 load time; knob
    # experiment.json "weight_load_banks", session C5): "spread" = the banks its PEs occupy when
    # placed as the compute assumes (concurrent_pes_per_bank PEs per bank, every bank first);
    # "packed" = ceil(PEs / pes_per_bank), the pre-C5 rule (a layer of <= pes_per_bank PEs writes
    # through one bank, although its compute runs on many).
    weight_load_banks: str = "spread"
    # Time to write the replicated input copies from the bank (tile) buffer into the PE rows
    # (knob experiment.json "input_copy_time", session C5): the same array-write rate as weight
    # copies (arrayWrite, dram.sources.md W4 / W7) in every bank the layer's PEs occupy. False =
    # copies cost energy only (pre-C5 A-2). Only with the input buffer (without it every copy
    # already crosses the host link).
    input_copy_time: bool = True

    @property
    def max_pe(self) -> int:
        return self.num_channels * self.banks_per_channel * self.pes_per_bank

    @property
    def concurrent_pes(self) -> int:
        return self.num_channels * self.banks_per_channel * self.concurrent_pes_per_bank

    def with_rows(self, num_row: int) -> "Hardware":
        d = asdict(self)
        d["num_row"] = int(num_row)
        return Hardware(**d)


def weight_load_banks(pes: int, hw: "Hardware") -> int:
    """Banks writing the weight copies of a layer of ``pes`` PEs (see ``Hardware.weight_load_banks``)."""
    if hw.weight_load_banks == "packed":
        return max(1, math.ceil(pes / hw.pes_per_bank))
    if hw.weight_load_banks == "spread":
        return max(1, min(hw.num_channels * hw.banks_per_channel, math.ceil(pes / hw.concurrent_pes_per_bank)))
    raise ValueError(f"weight_load_banks = {hw.weight_load_banks!r} (spread | packed)")


def _experiment_knob(name: str):
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data_config", "experiment.json")
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)[name]


def load_hardware(path: str, substrate: str, num_row: Optional[int] = None,
                  overrides: Optional[Dict[str, object]] = None) -> Hardware:
    """Read ``dram.json``. ``substrate`` is "magic" or "majority"."""
    with open(path, "r", encoding="utf-8") as f:
        d = json.load(f)
    sub = substrate.lower()
    if sub not in d["substrates"]:
        raise ValueError(f"substrate {substrate!r} not in {path}")
    s = d["substrates"][sub]
    g = d["geometry"]
    hw = dict(
        substrate=sub,
        data_width=int(d["dataWidth"]),
        num_row=int(num_row if num_row is not None else d["numRow"]),
        num_col=int(g["numCol"]),
        num_channels=int(g["numChannels"]),
        banks_per_channel=int(g["banksPerChannel"]),
        pes_per_bank=int(g["pesPerBank"]),
        concurrent_pes_per_bank=int(s["concurrentPEsPerBank"]),
        # multiplication = n shift-and-add steps (user decision 2026-12-07)
        e_mul=float(d["mulAsAdds"]) * float(s["E_add_pJ_per_lane"]),
        e_add=float(s["E_add_pJ_per_lane"]),
        l_mul=float(d["mulAsAdds"]) * float(s["L_add_ns"]),
        l_add=float(s["L_add_ns"]),
        compute_per_active_column=bool(s["computePerActiveColumn"]),
        e_host_bit=float(d["io"]["E_data_pJ_per_bit"]),  # E_data (A5)
        e_local_bit=float(d["io"]["E_local_pJ_per_bit"]),
        e_array_write_bit=float(s["E_array_write_pJ_per_bit"]),
        ch_bw=float(d["io"]["chBW_bits_per_ns"]),
        input_buffer=bool(d.get("inputBuffer", False)),
        array_write_bw_per_bank=(float(s["arrayWrite"]["row_bits"]) / float(s["arrayWrite"]["ns_per_row"])
                                 if "arrayWrite" in s else None),
        weight_load_banks=str(_experiment_knob("weight_load_banks")),
        input_copy_time=bool(_experiment_knob("input_copy_time")),
    )
    if overrides:
        for k, v in overrides.items():
            if k not in hw:
                raise KeyError(f"unknown hardware override {k!r}")
            hw[k] = v if hw[k] is None else type(hw[k])(v)
    return Hardware(**hw)


# ------------------------------------------------------------------------- #
# Counts                                                                     #
# ------------------------------------------------------------------------- #

def pass_dims(kernel: str) -> Tuple[int, ...]:
    """Genome indices of the weight-free dimensions that may carry passes (L3).
    conv2d [N,K,P,Q,C,R,S] (depthwise [N,C,P,Q,1,R,S]): the filter column uses K/C, R, S, so N,
    P, Q. GEMM [N,K=1,P,Q,R]: the filter column uses R, Q, N, so K and P."""
    if kernel == "conv2d":
        return (0, 2, 3)
    if kernel == "gemm":
        return (1, 2)
    raise ValueError(kernel)


def passes_of(kernel: str, triples: Sequence[Sequence[int]]) -> int:
    """T = prod of L3 over the pass dimensions; 1 for plain triples. L3 > 1 on any other
    dimension is an error (passes over K/C/R/S would change the weights between passes)."""
    pd = pass_dims(kernel)
    T = 1
    for i, t in enumerate(triples):
        if len(t) == 3:
            continue
        if len(t) != 4:
            raise ValueError(f"factor tuple of length {len(t)}")
        if t[3] != 1:
            if i not in pd:
                raise ValueError(f"L3 = {t[3]} on dimension {i}, which is not weight-free")
            T *= int(t[3])
    return T


def alpha_level0(comb: int, L2: int, L1: int) -> int:
    """Step size of the level-0 index for loop order ``comb`` (Appendix A; matches
    ``coefficients.comb_vectors``: level-0 coefficient of combs 0..5)."""
    return (L2 * L1, L2, 1, 1, L2 * L1, L1)[comb]


def tau(n_out: int, n_tap: int, a_out: int, a_tap: int) -> int:
    """Distinct input coordinates of ``a_out*p + a_tap*r`` for p<n_out, r<n_tap (Appendix A):
    min(n_out*n_tap, (a_out(n_out-1) + a_tap(n_tap-1)) / gcd(a_out, a_tap) + 1)."""
    g = math.gcd(a_out, a_tap)
    span = a_out * (n_out - 1) + a_tap * (n_tap - 1)
    return min(n_out * n_tap, span // g + 1)


@dataclass(frozen=True)
class LayerCounts:
    kernel: str
    n_pe: int
    col_pe: int
    in_col: int
    fil_col: int
    out_col: int
    n_mult: int              # per column (= PE-wide sequential multiplies)
    n_red: int               # per column
    rows_needed: int         # (in + fil + out) * D
    bits_in: int             # replicated input bits written into PEs
    bits_out: int            # partial-sum bits read out of PEs
    bits_filt: int           # replicated filter bits stored in PEs
    unique_in_bits: int
    unique_out_bits: int
    unique_filt_bits: int
    macs: int                # total MACs of the layer (check: n_mult * n_pe * col_pe * passes)
    operands_are_activations: bool = False
    passes: int = 1          # T = prod L3 over pass_dims (weight-stationary passes, P3b)


def layer_counts(
    kernel: str,
    problem: Sequence[int],
    triples: Sequence[Tuple[int, int, int]],
    combs: Optional[Sequence[int]],
    *,
    stride: Tuple[int, int],
    dilation: Tuple[int, int],
    data_width: int,
    depthwise: bool = False,
    operands_are_activations: bool = False,
) -> LayerCounts:
    """``triples[i] = (L2, L1, L0)`` or ``(L2, L1, L0, L3)`` (L3 only on ``pass_dims``);
    ``combs`` = loop-order index for (P, Q, R, S) in genome order (``genome[n:n+4]``), conv only.
    L3 slices the L2 index (see the module docstring): the level-0 steps use L2 x L3, so every
    per-column count equals that of the T = 1 mapping (L2 L3, L1, L0); only the PE count
    (T times fewer) and the bits summed over PEs and passes change."""
    D = int(data_width)
    T = passes_of(kernel, triples)
    l2 = [t[0] for t in triples]
    l1 = [t[1] for t in triples]
    l0 = [t[2] for t in triples]
    l2_layout = [t[0] * (t[3] if len(t) == 4 else 1) for t in triples]  # L2 x L3
    n_pe = math.prod(l2)
    col_pe = math.prod(l1)
    n_mult = math.prod(l0)
    if kernel == "conv2d":
        N, K, P, Q, C, R, S = range(7)
        assert combs is not None and len(combs) == 4
        cP, cQ, cR, cS = combs  # genome order is P, Q, R, S (coefficients.conv2d_coeff_triples)
        aP = alpha_level0(cP, l2_layout[P], l1[P])
        aQ = alpha_level0(cQ, l2_layout[Q], l1[Q])
        aR = alpha_level0(cR, l2_layout[R], l1[R])
        aS = alpha_level0(cS, l2_layout[S], l1[S])
        s_h, s_w = int(stride[0]), int(stride[1])
        d_h, d_w = int(dilation[0]), int(dilation[1])
        t_pr = tau(l0[P], l0[R], aP * s_h, aR * d_h)
        t_qs = tau(l0[Q], l0[S], aQ * s_w, aS * d_w)
        in_col = l0[N] * t_pr * t_qs * l0[C] * (l0[K] if depthwise else 1)
        fil_col = l0[K] * l0[R] * l0[S] * l0[C]
        out_col = l0[N] * l0[P] * l0[Q] * l0[K]
        n_red = out_col * (l0[R] * l0[S] * l0[C] - 1)
        bN, bK, bP, bQ, bC, bR, bS = problem
        H = (bP - 1) * s_h + (bR - 1) * d_h + 1
        W = (bQ - 1) * s_w + (bS - 1) * d_w + 1
        unique_in = bN * (bK if depthwise else bC) * H * W
        unique_out = bN * bK * bP * bQ
        unique_filt = bK * bC * bR * bS
        macs = bN * bK * bP * bQ * bC * bR * bS
    elif kernel == "gemm":
        FN, FK, FP, FQ, FR = range(5)
        in_col = l0[FQ] * l0[FP] * l0[FN]
        fil_col = l0[FR] * l0[FQ] * l0[FN]
        out_col = l0[FP] * l0[FR] * l0[FN]
        n_red = out_col * (l0[FQ] - 1)
        bN, bK, bP, bQ, bR = problem
        unique_in = bN * bP * bQ
        unique_out = bN * bP * bR
        unique_filt = bN * bQ * bR
        macs = bN * bK * bP * bQ * bR
    else:
        raise ValueError(kernel)
    reps = n_pe * col_pe
    reps_t = reps * T        # (PE, column) slots over all passes; == reps when T = 1
    return LayerCounts(
        kernel=kernel,
        n_pe=n_pe,
        col_pe=col_pe,
        in_col=in_col,
        fil_col=fil_col,
        out_col=out_col,
        n_mult=n_mult,
        n_red=n_red,
        rows_needed=(in_col + fil_col + out_col) * D,
        bits_in=reps_t * in_col * D,
        bits_out=reps_t * out_col * D,
        bits_filt=reps * fil_col * D,      # weights stay over the passes: T times fewer copies
        unique_in_bits=unique_in * D,
        unique_out_bits=unique_out * D,
        unique_filt_bits=unique_filt * D,
        macs=macs,
        operands_are_activations=operands_are_activations,
        passes=T,
    )


# ------------------------------------------------------------------------- #
# Constraints                                                                #
# ------------------------------------------------------------------------- #

@dataclass(frozen=True)
class Violations:
    pe: float    # relative excess over the chip's PEs (0 = within)
    col: float   # relative excess over columns per PE
    row: float   # relative excess over usable rows per PE
    t: float = -1.0  # relative excess of the passes over max_T (P3b; -1 = no limit)

    @property
    def feasible(self) -> bool:
        return self.pe <= 0 and self.col <= 0 and self.row <= 0 and self.t <= 0

    @property
    def total(self) -> float:
        return max(0.0, self.pe) + max(0.0, self.col) + max(0.0, self.row) + max(0.0, self.t)


def violations(c: LayerCounts, hw: Hardware, pe_budget: Optional[int] = None,
               max_T: Optional[int] = None) -> Violations:
    """Eq. (con1)-(con3). ``pe_budget`` defaults to the whole chip (per-layer cap, P1).
    ``max_T`` (P3b knob): at most that many passes per layer; None = no limit."""
    cap = hw.max_pe if pe_budget is None else int(pe_budget)
    return Violations(
        pe=c.n_pe / cap - 1.0,
        col=c.col_pe / hw.num_col - 1.0,
        row=c.rows_needed / hw.num_row - 1.0,
        t=-1.0 if max_T is None else c.passes / int(max_T) - 1.0,
    )


# ------------------------------------------------------------------------- #
# Energy and latency                                                         #
# ------------------------------------------------------------------------- #

@dataclass(frozen=True)
class Breakdown:
    e_in: float
    e_out: float
    e_mul: float
    e_red: float
    e_intra: float
    e_act_operand: float
    e_filt_once: float          # reported separately (D5), not in ``total``
    total: float                # energy per inference, pJ
    t_io: float                 # ns
    t_compute: float            # ns
    latency: float              # ns
    passes: int = 1             # T (weight-stationary passes, P3b)
    t_copy: float = 0.0         # ns, input copies buffer -> PE rows (knob input_copy_time), in latency

    def as_dict(self) -> Dict[str, float]:
        return asdict(self)


def _move_energy(bits_replicated: int, bits_unique: int, hw: Hardware) -> float:
    """Host -> PEs. Without the buffer every replicated copy crosses the host link; with the
    bank/tile input buffer (D6) unique bits cross it once and copies are made in the bank."""
    # E_data (3.97 pJ/bit) is the whole HBM2 access: activation + on-die movement + I/O
    # [OCONNOR17]. With the buffer, a unique bit pays the part up to the bank buffer
    # (E_data - E_local) once and each copy pays the bank-internal part E_local, so with no
    # replication both cases cost the same.
    if hw.input_buffer:
        return (bits_unique * (hw.e_host_bit - hw.e_local_bit)
                + bits_replicated * (hw.e_local_bit + hw.e_array_write_bit))
    return bits_replicated * (hw.e_host_bit + hw.e_array_write_bit)


def _host_bits(bits_replicated: int, bits_unique: int, hw: Hardware) -> int:
    return bits_unique if hw.input_buffer else bits_replicated


def evaluate(c: LayerCounts, hw: Hardware, *, intra_bits: int = 0, e_intra_bit: float = 0.0) -> Breakdown:
    e_in = _move_energy(c.bits_in, c.unique_in_bits, hw)
    # Outputs (all column partial sums) are read out of the PEs and sent to the host,
    # which finishes cross-column / cross-PE reductions.
    e_out = c.bits_out * hw.e_host_bit
    lanes = c.col_pe if hw.compute_per_active_column else hw.num_col
    # PE-passes: each of the T passes runs the same per-column sequence on N_PE PEs. The
    # integer product n_pe * passes keeps the float result identical when a factor moves
    # between L2 and L3, and identical to the pre-P3b model when T = 1.
    pe_passes = c.n_pe * c.passes
    e_mul = float(c.n_mult) * pe_passes * lanes * hw.e_mul
    e_red = float(c.n_red) * pe_passes * lanes * hw.e_add
    e_intra = float(intra_bits) * e_intra_bit
    e_filt = _move_energy(c.bits_filt, c.unique_filt_bits, hw)
    if c.operands_are_activations:
        e_act_operand, e_filt_once = e_filt, 0.0
    else:
        e_act_operand, e_filt_once = 0.0, e_filt
    total = e_in + e_out + e_mul + e_red + e_intra + e_act_operand

    # Latency: host link shared by the channels the layer's PEs are spread over; compute is
    # bit-serial SIMD, PEs run concurrently up to the chip's concurrency, in waves beyond it.
    host_bits = _host_bits(c.bits_in, c.unique_in_bits, hw) + c.bits_out
    if c.operands_are_activations:
        host_bits += _host_bits(c.bits_filt, c.unique_filt_bits, hw)
    nch = max(1, min(hw.num_channels, c.n_pe))
    t_io = host_bits / (nch * hw.ch_bw)
    # Passes run one after another (no overlap: lockstep, D19, and the shared input rows); each
    # pass runs its N_PE PEs in waves of the chip's concurrency.
    waves = math.ceil(c.n_pe / hw.concurrent_pes) * c.passes
    t_compute = (c.n_mult * hw.l_mul + c.n_red * hw.l_add) * waves
    t_copy = 0.0
    if hw.input_copy_time and hw.input_buffer and hw.array_write_bw_per_bank:
        copy_bits = c.bits_in + (c.bits_filt if c.operands_are_activations else 0)
        banks = max(1, min(hw.num_channels * hw.banks_per_channel, math.ceil(c.n_pe / hw.concurrent_pes_per_bank)))
        t_copy = copy_bits / (banks * hw.array_write_bw_per_bank)
    return Breakdown(
        e_in=e_in, e_out=e_out, e_mul=e_mul, e_red=e_red, e_intra=e_intra,
        e_act_operand=e_act_operand, e_filt_once=e_filt_once, total=total,
        t_io=t_io, t_compute=t_compute, latency=t_io + t_compute + t_copy, passes=c.passes, t_copy=t_copy,
    )
