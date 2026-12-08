# GA ablation (R2.6): population and tournament size

Bench (`bench/ga_bench.py`): 32 layers x 2 substrates, production operators (F3 F4 F6 F10, passes), 200 generations. Population rows: 10 seeds (existing `bench/out_popsweep` runs); tournament k = 2 / 5 at population 1024: 5 seeds (session C4). Default = population 1024, k = 3. Gap = final energy / best known for the (layer, substrate) - 1.

| Variant | Mean run | Median run | Worst run | Best of 5 | Within 1% | Infeasible runs | Evals/run | s/run |
|---|---|---|---|---|---|---|---|---|
| K:F3+F4+F6+F10+P+N512G200 | +0.07% | +0.00% | +7.95% | +0.00% | 99% | 0/640 | 71.7k | 6.71 |
| K:F3+F4+F6+F10+P+N1024G200 | +0.02% | +0.00% | +2.89% | +0.00% | 99% | 0/640 | 139.6k | 13.20 |
| K:F3+F4+F6+F10+P+N2048G200 | +0.02% | +0.00% | +7.95% | +0.00% | 100% | 0/640 | 270.2k | 26.04 |
| K:F3+F4+F6+F10+P+N1024G200+T2 | +0.03% | +0.00% | +7.95% | +0.00% | 99% | 0/320 | 145.6k | 21.61 |
| K:F3+F4+F6+F10+P+N1024G200+T5 | +0.03% | +0.00% | +7.95% | +0.00% | 99% | 0/320 | 136.1k | 21.21 |
