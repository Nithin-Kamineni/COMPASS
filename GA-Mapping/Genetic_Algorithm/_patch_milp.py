from pathlib import Path

p = Path("Comparision_Studies/Genetic_Algorithm/milp_analytical.py")
t = p.read_text(encoding="utf-8")

old = """@dataclass(frozen=True)
class ArchAnalytical:
    num_row: int
    num_col: int
    sys_bandwidth: int
    data_width: int
    row_act: int


def arch_from_dram_dict(d: Dict[str, Any]) -> ArchAnalytical:
    return ArchAnalytical(
        num_row=int(d[\"numRow\"]),
        num_col=int(d[\"numCol\"]),
        sys_bandwidth=int(d.get(\"SysBandWidth\", d.get(\"PEBandWidth\", 256))),
        data_width=int(d.get(\"dataWidth\", 16)),
        row_act=int(d.get(\"rowAct\", 0)),
    )"""

new = """@dataclass(frozen=True)
class ArchAnalytical:
    num_row: int
    num_col: int
    sys_bandwidth: int
    data_width: int
    row_act: int
    mul_lat: int
    add_lat: int


def arch_from_dram_dict(d: Dict[str, Any]) -> ArchAnalytical:
    return ArchAnalytical(
        num_row=int(d[\"numRow\"]),
        num_col=int(d[\"numCol\"]),
        sys_bandwidth=int(d.get(\"SysBandWidth\", d.get(\"PEBandWidth\", 256))),
        data_width=int(d.get(\"dataWidth\", 16)),
        row_act=int(d.get(\"rowAct\", 0)),
        mul_lat=int(d.get(\"mulLat\", 0)),
        add_lat=int(d.get(\"addLat\", 0)),
    )"""

if old not in t:
    raise SystemExit("pattern not found for ArchAnalytical")
t = t.replace(old, new)

append = """


def pum_milp_objective(
    snap: MilpAnalyticalSnapshot,
    mul_lat: int,
    add_lat: int,
    *,
    col_mul_weight: float = 1.0,
    col_add_weight: float = 1.0,
    out_trans_weight: float = 1.0,
    in_loading_weight: float = 1.0,
    io_only: bool = False,
) -> float:
    \"\"\"
    Weighted PUM objective matching DataLayoutMILP cost breakdown (finalOutCostVar,
    finalInCostVar with bandwidth and row activation; optional mul or red terms).

    io_only: only I/O cost vars (Conv2D obj method 0 when mul or red are commented out).
    \"\"\"
    out_io = (
        snap.final_out_cost_var * out_trans_weight
        + snap.final_in_cost_var * in_loading_weight
    )
    if io_only:
        return float(out_io)
    cost_mul = snap.mul_operations * mul_lat * col_mul_weight
    cost_add = snap.red_operations * add_lat * col_add_weight
    return float(cost_mul + cost_add + out_io)
"""

if "def pum_milp_objective" not in t:
    t = t.rstrip() + append + "\n"

p.write_text(t, encoding="utf-8")
print("milp_analytical ok")
