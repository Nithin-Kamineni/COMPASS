"""Run from GA-Mapping/ on a compute node (ml python/3.10; needs pulp): python3 tools/passes_estimate.py
Estimate for the plan page: A (groups + reload) vs fixed uniform T vs per-layer searched T.
Uses each layer's energy-best archived mapping; T divides the L2 factors of the weight-free dims
(conv N,P,Q; gemm K,P). Energy is unchanged by T; per-layer T minimises total latency under the
chip capacity (exact MCKP). Run from GA-Mapping/."""
import json, math, os, sys
sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.join(os.getcwd(), "tools"))
import fit_report as fr
from Genetic_Algorithm import allocator as al
from Genetic_Algorithm import config as cfg
from Genetic_Algorithm.ga_optimizer import apply_arch_from_file, load_problem_mlir, with_num_row, decode_genome


def divisors(n):
    return [d for d in range(1, n + 1) if n % d == 0]


EXP_A = cfg.load_experiment(overrides={"passes": False})   # the option-A archives
arc = fr.load_archives(os.path.join(fr.ROOT, "results_rev1", "archives_v2"), EXP_A)
fit = {(r["model"], r["substrate"]): r for r in json.load(open("results_rev1/fit_report_v2.json"))}
out = {}
for m in ["resnet50", "vgg16", "unet", "resnet152", "bert"]:
    for sub in fr.SUBSTRATES:
        rows = []
        hw = None
        for f in fr.model_layers(m):
            s = with_num_row(apply_arch_from_file(load_problem_mlir(f), fr.ARCH, sub), cfg.row_budget(EXP_A, sub))
            hw = s.hw
            p = min(arc[(fr.shape_key(s), sub)], key=lambda q: (q.energy, q.pe))
            triples, _ = decode_genome(s, p.genome)
            dims = (0, 2, 3) if s.kernel == "conv2d" else (1, 2)
            l2 = math.prod(triples[d][0] for d in dims)
            waves = math.ceil(p.pe / hw.concurrent_pes)
            unit = p.t_compute / waves
            opts = []
            for T in divisors(l2):
                pe = p.pe // T
                lat = p.t_io + T * unit * math.ceil(pe / hw.concurrent_pes)
                opts.append((T, pe, lat))
            rows.append(dict(name=os.path.basename(f), e=p.energy, opts=opts, pe1=p.pe, lat1=p.latency))
        cap = hw.max_pe
        # searched per layer
        layers = [[al.Point(energy=o[2], energy_reload=o[2], pe=o[1], latency=o[2], t_io=0, t_compute=0,
                            e_filt=0, bits_filt=0) for o in r["opts"]] for r in rows]
        ch = al.mckp(layers, cap, key="energy", solver="ilp")
        Ts = [rows[i]["opts"][j][0] for i, j in enumerate(ch)]
        lat_s = sum(rows[i]["opts"][j][2] for i, j in enumerate(ch))
        pe_s = sum(rows[i]["opts"][j][1] for i, j in enumerate(ch))
        # uniform T: smallest T such that it fits; each layer uses its largest divisor <= T
        for Tu in range(1, 100000):
            sel = [max(o for o in r["opts"] if o[0] <= Tu) for r in rows]
            if sum(o[1] for o in sel) <= cap:
                break
        lat_u = sum(o[2] for o in sel)
        A = fit[(m, sub)]["plan8"]
        lat_res = sum(r["lat1"] for r in rows)
        out[(m, sub)] = dict(T_uniform=Tu, lat_uniform=lat_u, lat_searched=lat_s, pe_searched=pe_s, cap=cap,
                             n_layers=len(rows), n_passes=sum(t > 1 for t in Ts), Ts=Ts,
                             lat_A=A["latency"], e_A=A["energy"], e_opt=sum(r["e"] for r in rows),
                             lat_T1=lat_res, pe_T1=sum(r["pe1"] for r in rows))
        o = out[(m, sub)]
        print(f"{m:10s} {sub:8s} layers {o['n_layers']:3d} with passes {o['n_passes']:3d}  maxT {max(Ts):4d} "
              f"| E A/opt {o['e_A']/o['e_opt']:.3f} | lat (rel. T=1, which does not fit) A {o['lat_A']/lat_res:.2f} "
              f"uniform(T={Tu}) {lat_u/lat_res:.2f} searched {lat_s/lat_res:.2f} | crossbars T=1 {o['pe_T1']/cap:.2f}x chip, "
              f"searched {pe_s/cap:.2f}", flush=True)
json.dump({f"{k[0]}|{k[1]}": v for k, v in out.items()}, open(os.path.join("results_rev1", "passes_estimate.json"), "w"))
