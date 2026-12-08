"""ARES (Cui et al., ICCAD'23; ``Baseline-Papers/ARES/GUIDE.md``, paper Sec. V-C) on our genome and
cost model, run as published (D27, ``published.py``).

The paper's whole search description (Sec. V-C): a GA whose genes are the loop binding and the
sizes of loops mapped to spatial and temporal dimensions; "the crossover operation happens between
two parent genomes, interchanging the value of tile sizes"; "mutation occurs within a genome by
changing the tile size, loop orders and parallel dimensions"; "the fitness is defined as the
execution time on the hardware simulator". On our genome: the loop binding and the spatial /
temporal loop sizes are the factor triples (L2, L1 spatial, L0 temporal), so these are exactly
GAMMA's crossover (swap one dimension's tile sizes) and GAMMA's tile, loop-order and
parallel-dimension mutations (``gamma.py`` in this package).

Objective: **latency** (with the weight load, D27), the only fitness ARES has (D23).
Not stated in the paper and taken from GAMMA (recorded in the P6 table's GUIDE line): population
200, crossover / mutation rates 0.5, three mutation tries per child, elite ratio 0.05, parents
ratio 0.4, uniform random initial population, invalid mappings get no fitness (never a parent),
best mapping ever evaluated returned, run until the equal evaluation budget (D22), our stall stop.
"""
from __future__ import annotations

import random
from typing import List

from ..ga_optimizer import ProblemSpec
from . import gamma

NAME = "ARES"
OBJECTIVE = "latency"
GRADED = False
SETTINGS = dict(gamma.SETTINGS, objective="latency incl. weight load (ARES has no energy model, D23)",
                unstated_settings_from="GAMMA")


def search(spec: ProblemSpec, fit, rng: random.Random) -> List[List[int]]:
    return gamma.gamma_ga(spec, fit, rng)
