"""
Parse single-layer Linalg MLIR text (no MLIR Python bindings).

Aligns with DataLayoutPass::parseConv2D / parseFC / parseBatchFC: shapes and
attributes on ``linalg.conv_2d_nchw_fchw``, ``linalg.matmul``, and
``linalg.batch_matmul`` (BERT FC).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List, Tuple


@dataclass(frozen=True)
class ParsedLayerProblem:
    """Intermediate result mapped to ``ProblemSpec`` by ``load_problem_mlir``."""

    kernel: str  # "conv2d" | "gemm"
    problem: List[int]
    num_banks: int
    dilation: Tuple[int, int]
    stride: Tuple[int, int]


_TENSOR_4D = re.compile(
    r"tensor<(\d+)x(\d+)x(\d+)x(\d+)x(?:f32|f16|bf16|f64)>"
)
_TENSOR_2D = re.compile(r"tensor<(\d+)x(\d+)x(?:f32|f16|bf16|f64)>")
_TENSOR_3D = re.compile(
    r"tensor<(\d+)x(\d+)x(\d+)x(?:f32|f16|bf16|f64)>"
)
_NUM_BANKS = re.compile(r"num_banks\s*=\s*(\d+)\s*:\s*i32")


def _parse_dense_pair(attr_block: str, name: str) -> Tuple[int, int]:
    """Parse strides or dilations from attribute block."""
    # Match name = dense<...>
    m = re.search(
        rf"{re.escape(name)}\s*=\s*dense<([^>]+)>\s*:",
        attr_block,
    )
    if not m:
        raise ValueError(f"Missing or invalid '{name}' in MLIR attributes")
    inner = m.group(1).strip()
    # dense<[a, b]>
    m2 = re.match(r"\[(\d+)\s*,\s*(\d+)\]", inner)
    if m2:
        return int(m2.group(1)), int(m2.group(2))
    # splat dense<N>
    if re.match(r"^\d+$", inner):
        v = int(inner)
        return v, v
    raise ValueError(f"Cannot parse {name} dense<{inner}>")


def _parse_num_banks(attr_block: str) -> int:
    m = _NUM_BANKS.search(attr_block)
    if not m:
        raise ValueError("Missing num_banks attribute (expected num_banks = <int> : i32)")
    return int(m.group(1))


def _extract_single_line_for_op(text: str, needle: str) -> List[str]:
    """Return full lines containing ``needle`` (one logical op per line in repo MLIR)."""
    hits = []
    for line in text.splitlines():
        if needle in line:
            hits.append(line.strip())
    return hits


def _shape_3d(t: str) -> Tuple[int, int, int]:
    """Parse ``tensor<BxPxQx...>`` (DataLayoutPass::parseBatchFC: N,P,Q on A)."""
    mm = _TENSOR_3D.search(t)
    if not mm:
        raise ValueError(f"Expected 3D tensor type, got: {t[:80]}")
    return int(mm.group(1)), int(mm.group(2)), int(mm.group(3))


def parse_mlir_layer_file(path: str) -> ParsedLayerProblem:
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()

    conv_lines = _extract_single_line_for_op(text, "linalg.conv_2d_nchw_fchw")
    matmul_lines = _extract_single_line_for_op(text, "linalg.matmul")
    batch_matmul_lines = _extract_single_line_for_op(text, "linalg.batch_matmul")

    n_ops = len(conv_lines) + len(matmul_lines) + len(batch_matmul_lines)
    if n_ops != 1:
        raise ValueError(
            "Expected exactly one of linalg.conv_2d_nchw_fchw, linalg.matmul, or "
            f"linalg.batch_matmul in {path!r}; found conv={len(conv_lines)}, "
            f"matmul={len(matmul_lines)}, batch_matmul={len(batch_matmul_lines)}"
        )

    if conv_lines:
        return _parse_conv_line(conv_lines[0])
    if matmul_lines:
        return _parse_matmul_line(matmul_lines[0])
    return _parse_batch_matmul_line(batch_matmul_lines[0])


def _parse_conv_line(line: str) -> ParsedLayerProblem:
    # Attributes: { ... } before ins
    m_attr = re.search(r"linalg\.conv_2d_nchw_fchw\s*\{([^}]*)\}", line)
    if not m_attr:
        raise ValueError("Malformed linalg.conv_2d_nchw_fchw (no attribute region)")
    attr_block = m_attr.group(1)
    num_banks = _parse_num_banks(attr_block)
    stride = _parse_dense_pair(attr_block, "strides")
    dilation = _parse_dense_pair(attr_block, "dilations")

    # ins(... : TYPE0, TYPE1) outs(... : TYPE2)
    m_ins = re.search(
        r"ins\s*\([^:]*:\s*([^,]+),\s*([^)]+)\)\s*outs\s*\([^:]*:\s*([^)]+)\)",
        line,
    )
    if not m_ins:
        raise ValueError("Could not parse conv ins/outs tensor types")
    t0, t1, t2 = m_ins.group(1).strip(), m_ins.group(2).strip(), m_ins.group(3).strip()

    def shape_4d(t: str) -> Tuple[int, int, int, int]:
        mm = _TENSOR_4D.search(t)
        if not mm:
            raise ValueError(f"Expected 4D tensor type, got: {t[:80]}")
        return tuple(int(x) for x in mm.groups())

    N, C_in, _H, _W = shape_4d(t0)
    K, C_f, R, S = shape_4d(t1)
    N2, K_out, P, Q = shape_4d(t2)
    if N != N2:
        raise ValueError(f"Batch mismatch: input N={N}, output N={N2}")
    if C_in != C_f:
        raise ValueError(f"Channel mismatch: input C={C_in}, filter C={C_f}")
    if K != K_out:
        raise ValueError(f"Output channels mismatch: filter K={K}, output K={K_out}")

    problem = [N, K, P, Q, C_f, R, S]
    return ParsedLayerProblem(
        kernel="conv2d",
        problem=problem,
        num_banks=num_banks,
        dilation=dilation,
        stride=stride,
    )


def _parse_matmul_line(line: str) -> ParsedLayerProblem:
    m_attr = re.search(r"linalg\.matmul\s*\{([^}]*)\}", line)
    if not m_attr:
        raise ValueError("Malformed linalg.matmul (no attribute region)")
    attr_block = m_attr.group(1)
    num_banks = _parse_num_banks(attr_block)

    # ins(%a, %b : Ta, Tb) — only input types needed (C++ parseFC convention).
    m_ins = re.search(r"ins\s*\([^:]*:\s*([^,]+),\s*([^)]+)\)", line)
    if not m_ins:
        raise ValueError("Could not parse matmul ins tensor types")
    ta, tb = m_ins.group(1).strip(), m_ins.group(2).strip()

    def shape_2d(t: str) -> Tuple[int, int]:
        mm = _TENSOR_2D.search(t)
        if not mm:
            raise ValueError(f"Expected 2D tensor type, got: {t[:80]}")
        return int(mm.group(1)), int(mm.group(2))

    P, Q = shape_2d(ta)
    Qb, R = shape_2d(tb)
    if Q != Qb:
        raise ValueError(f"matmul inner dim mismatch: A columns Q={Q}, B rows Qb={Qb}")

    problem = [1, 1, P, Q, R]
    return ParsedLayerProblem(
        kernel="gemm",
        problem=problem,
        num_banks=num_banks,
        dilation=(1, 1),
        stride=(1, 1),
    )


def _parse_batch_matmul_line(line: str) -> ParsedLayerProblem:
    """Batch matmul: ``mat_A`` BxPxQ, ``mat_B`` BxQbxR → problem [N,K,P,Q,R] with K=1 (parseBatchFC)."""
    m_attr = re.search(r"linalg\.batch_matmul\s*\{([^}]*)\}", line)
    if not m_attr:
        raise ValueError("Malformed linalg.batch_matmul (no attribute region)")
    attr_block = m_attr.group(1)
    num_banks = _parse_num_banks(attr_block)

    m_ins = re.search(r"ins\s*\([^:]*:\s*([^,]+),\s*([^)]+)\)", line)
    if not m_ins:
        raise ValueError("Could not parse batch_matmul ins tensor types")
    ta, tb = m_ins.group(1).strip(), m_ins.group(2).strip()

    N, P, Q = _shape_3d(ta)
    Nb, Qb, R = _shape_3d(tb)
    if N != Nb:
        raise ValueError(
            f"batch_matmul batch mismatch: A batch N={N}, B batch={Nb}"
        )
    if Q != Qb:
        raise ValueError(
            f"batch_matmul inner dim mismatch: A dim Q={Q}, B dim1 Qb={Qb}"
        )

    problem = [N, 1, P, Q, R]
    return ParsedLayerProblem(
        kernel="gemm",
        problem=problem,
        num_banks=num_banks,
        dilation=(1, 1),
        stride=(1, 1),
    )
