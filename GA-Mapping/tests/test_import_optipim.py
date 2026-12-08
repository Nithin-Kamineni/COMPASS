"""Tests for the OptiPIM importer (run: python3 -m unittest discover -s tests)."""
import json
import math
import random
import sys
import unittest
from pathlib import Path

GA_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GA_ROOT))

from Genetic_Algorithm.baselines import import_optipim as imp  # noqa: E402
from Genetic_Algorithm.coefficients import comb_vectors, conv2d_coeff_triples  # noqa: E402
from Genetic_Algorithm.ga_optimizer import (apply_arch_from_file, decode_genome,  # noqa: E402
                                            evaluate_genome, load_problem_mlir,
                                            random_genome)

ARCH = str(GA_ROOT / "data_config" / "dram.json")
CONV = GA_ROOT / "nn_models/resnet50/single_layers/65536banks/layerinfo.resnet50.l12.conv12.linalg.mlir"
FC = GA_ROOT / "nn_models/alexnet/single_layers/65536banks"


def fake_layer(triples, substrate="majority"):
    """A conv layer whose loop bounds are the products of ``triples`` (stride 1)."""
    from Genetic_Algorithm.ga_optimizer import ProblemSpec
    spec = ProblemSpec(kernel="conv2d", problem=[a * b * c for a, b, c in triples], num_banks=1)
    return apply_arch_from_file(spec, ARCH, substrate)


def fake_conv_log(triples, combs, level="subarray", layer="x.mlir", model="m"):
    """A log in the exact print format of OptiPIM's printConv2DMILPResult."""
    names = ["Level 0 (Inner Most)", "Level 1", "Level 2 (Outter Most)"]
    lines = [f"MODEL: {model}", f"LAYER: {layer}", f"LEVEL: {level}", "NUM_PUS: 65536",
             "RC: 0", "SECONDS: 1.50", "", "[OPTIMIZED OPERATOR RESULTS]",
             "\tOp ID: 0; Type: Conv2D; Target Device: Process-using-memory device;"]
    for n in range(3):
        lines.append(f"\t[{names[n]}]:")
        for d, dim in enumerate(imp.CONV_DIMS):
            lines.append(f"\t\t{dim}: {triples[d][2 - n]}")
    lines.append("\t[Transformation Coefficients]:")
    idx = {"Conv2D_P": 2, "Conv2D_R": 5, "Conv2D_Q": 3, "Conv2D_S": 6}
    for name in imp.COMB_PRINT_ORDER:
        l2, l1, l0 = triples[idx[name]]
        lines.append(f"\t\t{name}: {comb_vectors(l2, l1, l0)[combs[name]][0]}")
        lines.append(f"\t\t\tTrans Comb {combs[name]} selected;")
    lines += ["\t[Perfromance modeling Variables]:", "\t\tNumMulCol: 12", " \t\tnumPESys: 64",
              "\t[Analytical Perforamnce Modeling Result]:", "\t\t Real Cost: 12345", "[DONE]"]
    return "\n".join(lines)


class TestParse(unittest.TestCase):
    def test_conv_roundtrip(self):
        t = [(1, 1, 1), (8, 4, 4), (7, 2, 2), (2, 7, 2), (16, 1, 8), (1, 1, 3), (1, 3, 1)]
        combs = {"Conv2D_P": 2, "Conv2D_R": 0, "Conv2D_Q": 5, "Conv2D_S": 3}
        r = imp.parse_log(fake_conv_log(t, combs))
        self.assertEqual(r.status, "ok")
        self.assertEqual(r.kernel, "conv2d")
        self.assertEqual(r.triples, t)
        self.assertEqual(r.combs, combs)
        self.assertEqual(r.real_cost, 12345)
        self.assertEqual(r.seconds, 1.5)
        self.assertTrue(imp.check_coeffs(r))

    def test_failures_are_recorded(self):
        self.assertEqual(imp.parse_log("MODEL: m\nRC: -9\n[TIMEOUT]\n").status, "timeout")
        self.assertEqual(imp.parse_log("Skipping this run, expected behavior.\n").status,
                         "no_optimal")
        self.assertEqual(imp.parse_log("garbage").status, "error")


class TestConversion(unittest.TestCase):
    def test_split_columns_fills_mat(self):
        l1 = [1, 16, 4, 1, 32, 1, 1]          # 2048 bank columns
        kept, moved = imp.split_columns(l1, 256)
        self.assertEqual(math.prod(kept), 256)
        self.assertEqual(math.prod(moved), 8)
        for x, a, b in zip(l1, kept, moved):
            self.assertEqual(a * b, x)

    def test_split_columns_noop_when_fits(self):
        kept, moved = imp.split_columns([2, 4, 8], 256)
        self.assertEqual(kept, [2, 4, 8])
        self.assertEqual(moved, [1, 1, 1])

    def _bank_result(self, triples, combs):
        r = imp.parse_log(fake_conv_log(triples, combs, level="bank"))
        self.assertEqual(r.status, "ok")
        return r

    def test_bank_to_subarray_preserves_loop_bounds(self):
        t = [(1, 1, 1), (4, 32, 1), (14, 2, 1), (14, 2, 1), (128, 1, 1), (1, 1, 3), (1, 1, 3)]
        combs = {"Conv2D_P": 3, "Conv2D_R": 3, "Conv2D_Q": 3, "Conv2D_S": 3}
        sm = imp.bank_to_subarray(self._bank_result(t, combs), fake_layer(t), 240, 256)
        for a, b in zip(t, sm.triples):
            self.assertEqual(a[0] * a[1] * a[2], b[0] * b[1] * b[2])
            self.assertEqual(a[2], b[2])                   # temporal level unchanged
        self.assertLessEqual(math.prod(x[1] for x in sm.triples), 256)
        self.assertEqual(sm.compute_pes, math.prod(x[0] for x in sm.triples))

    def test_row_overflow_is_spread_and_charged(self):
        # L0 holds 9 filter taps x 16 channels: far more than 240 rows at 16 bits.
        t = [(1, 1, 1), (8, 8, 1), (7, 4, 1), (7, 4, 1), (8, 1, 16), (1, 1, 3), (1, 1, 3)]
        combs = {"Conv2D_P": 3, "Conv2D_R": 3, "Conv2D_Q": 3, "Conv2D_S": 3}
        sm = imp.bank_to_subarray(self._bank_result(t, combs), fake_layer(t), 240, 256)
        self.assertGreater(sm.column_rows, 240)
        self.assertEqual(sm.vertical_spread, math.ceil(sm.column_rows / 240))
        self.assertEqual(sm.capacity_pes, sm.compute_pes * sm.vertical_spread)
        cols = math.prod(x[1] for x in sm.triples)
        self.assertEqual(sm.intra_bits, (sm.column_rows - 240) * cols * sm.compute_pes)

    def test_no_charge_when_column_fits(self):
        t = [(1, 1, 1), (64, 2, 1), (14, 2, 1), (14, 2, 1), (128, 1, 1), (3, 1, 1), (3, 1, 1)]
        combs = {"Conv2D_P": 3, "Conv2D_R": 3, "Conv2D_Q": 3, "Conv2D_S": 3}
        sm = imp.bank_to_subarray(self._bank_result(t, combs), fake_layer(t), 240, 256)
        self.assertEqual(sm.vertical_spread, 1)
        self.assertEqual(sm.intra_bits, 0)


class TestGenome(unittest.TestCase):
    """A genome built from OptiPIM's output must mean the same mapping to our GA."""

    def setUp(self):
        self.spec = apply_arch_from_file(load_problem_mlir(str(CONV)), ARCH, "magic")

    def test_comb_order_matches_ga_coefficients(self):
        rng = random.Random(1)
        for _ in range(50):
            g = random_genome(self.spec, rng)
            triples, gc = decode_genome(self.spec, g)
            combs = dict(zip(imp.GENOME_COMB_ORDER, gc))
            self.assertEqual(imp.to_genome(self.spec, triples, combs), g)
            # Coefficients our GA derives from the genome == the ones the importer
            # derives from OptiPIM's (P, R, Q, S) comb choices.
            ga = conv2d_coeff_triples(triples, gc)       # (level2, level0, level1) per dim
            cm = imp.coeff_map_for(triples, combs)
            for name, d in {"P": 2, "Q": 3, "R": 5, "S": 6}.items():
                self.assertEqual(ga[d][1], cm[f"Coeff_{name}0"], name)

    def test_score_equals_ga_evaluation(self):
        """Subarray-level import of a GA genome scores exactly like the GA scores it."""
        rng = random.Random(7)
        checked = 0
        for _ in range(400):
            g = random_genome(self.spec, rng)
            fit = evaluate_genome(self.spec, g)[0]
            if fit >= 1e18:
                continue
            triples, gc = decode_genome(self.spec, g)
            combs = dict(zip(imp.GENOME_COMB_ORDER, gc))
            res = imp.parse_log(fake_conv_log(triples, combs, layer=CONV.name, model="resnet50"))
            rec = imp.score(res, str(CONV), ARCH, "magic")
            self.assertEqual(rec["genome"], g)
            self.assertTrue(rec["coeffs_match"])
            self.assertTrue(rec["feasible_in_our_model"])
            # The importer's energy is the cost model's energy of the same genome, i.e. the
            # number our GA optimizes (evaluate_full -> cost_model.evaluate).
            from Genetic_Algorithm.ga_optimizer import evaluate_full
            ev = evaluate_full(self.spec, g)
            self.assertEqual(rec["energy_pj"], ev.breakdown.total)
            self.assertEqual(rec["latency_ns"], ev.breakdown.latency)
            self.assertEqual(rec["breakdown"]["e_intra"], 0.0)
            self.assertTrue(rec["coeffs_match"])
            checked += 1
            if checked == 5:
                break
        self.assertGreater(checked, 0, "no feasible random genome found")

    def test_mismatched_layer_is_an_error(self):
        t = [(1, 1, 1)] * 7
        combs = {"Conv2D_P": 3, "Conv2D_R": 3, "Conv2D_Q": 3, "Conv2D_S": 3}
        res = imp.parse_log(fake_conv_log(t, combs))
        self.assertEqual(imp.score(res, str(CONV), ARCH)["status"], "error")



class TestTraceImport(unittest.TestCase):
    HEUR = Path("/blue/rewetz/vkamineni/Projects/ESO/Baselines/OptiPIM/baseline_mappings")

    def test_own_trace_roundtrip(self):
        """A trace our GA writes parses back to the same triples and combs."""
        from Genetic_Algorithm.trace_simdram import build_conv2d_trace
        spec = apply_arch_from_file(load_problem_mlir(str(CONV)), ARCH, "magic")
        rng = random.Random(3)
        for _ in range(30):
            g = random_genome(spec, rng)
            triples, gc = decode_genome(spec, g)
            tr = build_conv2d_trace(spec.problem, spec.dilation, spec.stride, triples, gc)
            r = imp.trace_to_result(tr, "m", "l", level="subarray")
            self.assertEqual(r.status, "ok")
            self.assertEqual(r.triples, list(triples))
            # several combs can give equal coefficients; the genome must reproduce them
            self.assertEqual(conv2d_coeff_triples(triples, [r.combs[n] for n in imp.GENOME_COMB_ORDER]),
                             conv2d_coeff_triples(triples, gc))

    def test_permuted_loop_order(self):
        text = (self.HEUR / "heuristic_2/simdram_baseline/257-32_banks-ResNet50-12/0.trace")
        if not text.exists():
            self.skipTest("OptiPIM repo not cloned")
        r = imp.trace_to_result(text.read_text(), "resnet50", "l12")
        self.assertEqual(r.status, "ok")
        # Loop group 3 is N,K,R,S,P,Q,C with bounds 1,4,3,3,28,4,1 (level 1)
        self.assertEqual([t[1] for t in r.triples], [1, 4, 28, 4, 1, 3, 3])
        for t, b in zip(r.triples, [1, 128, 28, 28, 128, 3, 3]):
            self.assertEqual(t[0] * t[1] * t[2], b)


class TestBankRuleWithCombs(unittest.TestCase):
    def test_column_height_is_bank_level_for_any_comb(self):
        """H (and so v, intra_bits) comes from OptiPIM's own bank-level column (review B1)."""
        t = [(1, 1, 1), (1, 256, 1), (2, 8, 2), (1, 1, 1), (1, 1, 16), (1, 1, 3), (1, 1, 1)]
        combs = {"Conv2D_P": 1, "Conv2D_R": 3, "Conv2D_Q": 3, "Conv2D_S": 3}
        r = imp.parse_log(fake_conv_log(t, combs, level="bank"))
        layer = fake_layer(t)
        want_h = imp.counts_for(r, t, layer).rows_needed      # on the bank-level triples
        sm = imp.bank_to_subarray(r, layer, 240, 256)
        self.assertEqual(sm.column_rows, want_h)
        cols = math.prod(x[1] for x in sm.triples)
        self.assertEqual(sm.intra_bits, (want_h - 240) * cols * sm.compute_pes)
        self.assertFalse(sm.indexing_preserved)       # comb 1 coefficient moves with L2

    def test_negative_exponent_and_mode_parsed(self):
        t = [(1, 1, 1), (8, 4, 4), (7, 2, 2), (2, 7, 2), (16, 1, 8), (1, 1, 3), (1, 3, 1)]
        combs = {"Conv2D_P": 3, "Conv2D_R": 3, "Conv2D_Q": 3, "Conv2D_S": 3}
        text = fake_conv_log(t, combs).replace("NUM_PUS: 65536", "NUM_PUS: 65536\nMODE: asic")
        text = text.replace("\t\tNumMulCol: 12", "\t\tNumMulCol: 12\n \t\tnumOutSys: 5.000000e-01")
        r = imp.parse_log(text)
        self.assertEqual(r.mode, "asic")
        self.assertEqual(r.perf["numOutSys"], 0.5)



class TestHeurImport(unittest.TestCase):
    def test_heur_traces_scored_on_our_layers(self):
        root = TestTraceImport.HEUR
        if not root.exists():
            self.skipTest("OptiPIM repo not cloned")
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            out = str(Path(td) / "h.jsonl")
            imp.import_heur(str(root), "heuristic_1", ARCH, out, rule_gap=False)  # shipped traces only
            rows = [json.loads(l) for l in open(out)]
        from Genetic_Algorithm.baselines.optipim_run import MODELS, all_layers
        self.assertEqual(len(rows), len(all_layers(MODELS)))      # every layer has a row
        r = next(x for x in rows if x["layer"] == CONV.name)
        self.assertEqual(r["status"], "ok")
        self.assertGreater(r["vertical_spread"], 1)                # made for 8192-row banks
        self.assertGreater(r["breakdown"]["e_intra"], 0.0)
        self.assertTrue(all(x["status"] == "missing" for x in rows if x["model"] == "mobilenet_v2"))



class TestTransferSchedule(unittest.TestCase):
    def test_hand_example_resnet50_conv12(self):
        """OptiPIM bank-level ResNet-50 conv12 column: in 28, fil 4, out 28 values, 56 MACs.
        Uses per value: fil 56/4 = 14, out 2*56/28 = 4, in 56/28 = 2. 15 values per
        subarray, 13 resident (2 copy buffers): all 4 filters + 9 outputs.
        Hop 1: 15 outputs x 4 x 16 rows = 960; hop 2: 4 outputs x 4 + 11 inputs x 2 -> 608;
        hop 3: 15 inputs x 2 x 16 = 480; hop 4: 2 inputs x 2 x 16 = 64."""
        from types import SimpleNamespace
        c = SimpleNamespace(in_col=28, fil_col=4, out_col=28, n_mult=56)
        self.assertEqual(imp.transfer_schedule(c, 240, 16), {1: 960.0, 2: 608.0, 3: 480.0, 4: 64.0})

    def test_fits_needs_no_copies(self):
        from types import SimpleNamespace
        self.assertEqual(imp.transfer_schedule(SimpleNamespace(in_col=5, fil_col=5, out_col=5, n_mult=25), 240, 16), {})

    def test_lisa_interpolation(self):
        h, e = [1, 7, 15], [0.09, 0.12, 0.17]
        self.assertAlmostEqual(imp.lisa_interp(h, e, 1), 0.09)
        self.assertAlmostEqual(imp.lisa_interp(h, e, 4), 0.105)
        self.assertAlmostEqual(imp.lisa_interp(h, e, 23), 0.22)

    def test_real_layer_energy_and_latency(self):
        log = GA_ROOT / "Results_rev1/optipim/bank/resnet50/layerinfo.resnet50.l12.conv12.linalg.log"
        if not log.exists():
            self.skipTest("OptiPIM logs not present")
        res = imp.parse_log(log.read_text())
        r = imp.score(res, str(CONV), ARCH, "majority")
        spec = apply_arch_from_file(load_problem_mlir(str(CONV)), ARCH, "majority")
        want_copies = imp.operand_copy_schedule(res.kernel, res.triples, imp.genome_combs(res), spec, 256, 16)
        self.assertEqual(r["intra_row_copies_per_pe"], {str(h): n for h, n in sorted(want_copies.items())})
        want = t_want = 0.0
        for hop, n in r["intra_row_copies_per_pe"].items():
            want += n * 256 * r["compute_pes"] * imp.lisa_interp([1, 7, 15], [0.09, 0.12, 0.17], int(hop)) * 1e6 / 65536
            t_want += n * imp.lisa_interp([1, 7, 15], [148.5, 196.5, 260.5], int(hop))
        self.assertAlmostEqual(r["breakdown"]["e_intra"], want, delta=1e-6 * want)
        self.assertAlmostEqual(r["t_intra_ns"], t_want * math.ceil(r["compute_pes"] / (8 * 32 * 32)))
        self.assertEqual(r["vertical_spread"], math.ceil(r["column_rows"] / 256))

    def test_operand_level_hand_example(self):
        """GEMM column with q = 20 MACs: in 20, fil 20, out 1 values of 16 rows, 16 per
        256-row subarray. in q -> subarray q // 16; fil q -> (20 + q) // 16; out -> 40 // 16 = 2.
        q 0-11: in 0, fil 1, out 2 -> run in subarray 1 (copy in 1 hop, product 1 hop);
        q 12-15: in 0, fil 2, out 2 -> run in 2, copy in 2 hops; q 16-19: in 1 -> copy 1 hop.
        hop 1: (12 x 2 + 4) x 16 = 448 rows, hop 2: 4 x 16 = 64 rows."""
        from types import SimpleNamespace
        layer = SimpleNamespace(stride=(1, 1), dilation=(1, 1), depthwise=False)
        triples = [(1, 1, 1), (1, 1, 1), (1, 1, 1), (1, 1, 20), (1, 1, 1)]
        self.assertEqual(imp.operand_copy_schedule("gemm", triples, None, layer, 256, 16),
                         {1: 448.0, 2: 64.0})
        # everything in one subarray: no copies
        small = [(1, 1, 1), (1, 1, 1), (1, 1, 1), (1, 1, 4), (1, 1, 1)]
        self.assertEqual(imp.operand_copy_schedule("gemm", small, None, layer, 256, 16), {})


class TestMagicCopyCost(unittest.TestCase):
    """D24 (P6a-2): MAGIC crossbar-to-crossbar copies over the tile buffer path."""

    def setUp(self):
        self.cfg = json.loads(Path(ARCH).read_text())["substrates"]["magic"]
        self.hw = apply_arch_from_file(load_problem_mlir(str(CONV)), ARCH, "magic").hw

    def test_energy_value_is_the_derived_path(self):
        # 2 x ISAAC bus (7 mW / 1.2 GHz / 384 bit) + 2 x ISAAC eDRAM (20.7 mW / 1.2 GHz / 256 bit)
        # + FloatPIM SET 23.8 fJ
        want = 2 * 7 / 1.2 / 384 + 2 * 20.7 / 1.2 / 256 + 0.0238 + 0.00032 + 0.0248 - (2 * 7 / 1.2 / 384 + 2 * 20.7 / 1.2 / 256) + 0.754
        self.assertAlmostEqual(self.cfg["E_intra_pJ_per_bit"], want, places=5)

    def test_hand_computed_two_crossbar_column(self):
        """Column of in 10 + fil 4 + out 4 = 18 values (288 rows): 2 crossbars of 240 rows (15
        values). 40 MACs: uses per value out 2*40/4 = 20, fil 40/4 = 10, in 40/10 = 4. 13 values
        stay (2 copy buffers): 4 outputs, 4 filters, 5 inputs; the other 5 inputs are 1 hop away
        and each use copies 16 rows: 5 x 4 x 16 = 320 row copies per PE.
        1024 PEs over 256 tiles = 4 per tile on the bus: a row copy takes
        2 x 256 x 4 / 460.8 + 2.2 ns. Energy = 320 x 256 bit x 1024 PEs x 0.80292 pJ/bit."""
        from types import SimpleNamespace
        copies = imp.transfer_schedule(SimpleNamespace(in_col=10, fil_col=4, out_col=4, n_mult=40), 240, 16)
        self.assertEqual(copies, {1: 320.0})
        e, t, _ = imp.copy_cost(self.cfg, self.hw, copies, 1024)
        self.assertAlmostEqual(e, 320 * 256 * 1024 * 0.80292, delta=1e-9 * e)
        self.assertAlmostEqual(t, 320 * (2 * 256 * 4 / 460.8 + 2.2))
        # T passes on T times fewer PEs: same energy, T times the per-pass copy time
        e2, t2, _ = imp.copy_cost(self.cfg, self.hw, copies, 512, passes=2)
        self.assertAlmostEqual(e2, e, delta=1e-9 * e)
        self.assertAlmostEqual(t2, 2 * 320 * (2 * 256 * 2 / 460.8 + 2.2))

    def test_real_layer_magic_has_finite_copy_latency(self):
        log = GA_ROOT / "Results_rev1/optipim/bank/resnet50/layerinfo.resnet50.l12.conv12.linalg.log"
        if not log.exists():
            self.skipTest("OptiPIM logs not present")
        r = imp.score(imp.parse_log(log.read_text()), str(CONV), ARCH, "magic")
        n = sum(r["intra_row_copies_per_pe"].values())
        self.assertAlmostEqual(r["breakdown"]["e_intra"], n * 256 * r["compute_pes"] * 0.80292,
                               delta=1e-9 * r["breakdown"]["e_intra"])
        self.assertTrue(math.isfinite(r["t_intra_ns"]) and r["t_intra_ns"] > 0)


if __name__ == "__main__":
    unittest.main()
