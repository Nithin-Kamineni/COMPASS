"""Rev-1 fixes to the single-layer workload files (A6, D12). Idempotent; run once from GA-Mapping/.

    python3 nn_models/rev1_fix_layers.py

What it changes (the pre-rev1 files are preserved in git tag ``pre-rev1``):

1. Depthwise convolutions (MobileNetV2, EfficientNet-B0). The original torch-mlir export dropped
   ``groups`` and wrote every depthwise layer as a dense C x C x R x S convolution, which counts
   C times too many weights and MACs. Each depthwise layer is rewritten as
   ``linalg.depthwise_conv_2d_nchw_chw`` with a C x R x S filter. Depthwise layers are identified
   by the torchvision module path (MobileNetV2: ``features.1.conv.0`` and ``features.N.conv.1``
   for N >= 2; EfficientNet-B0: ``features.1.0.block.0`` and ``features.N.M.block.1`` for N >= 2)
   and checked to be square (K == C) with a spatial kernel.

2. Transposed convolutions (U-Net). The export skipped the four ``ConvTranspose2d(k=2, s=2)``
   up-convolutions of mateuszbuda/brain-segmentation-pytorch. A transposed convolution with
   kernel k = stride s is written in its exact polyphase (sub-pixel) form: s*s independent
   1x1 convolutions over the low-resolution input, i.e. one 1x1 convolution with
   K' = K*s*s output channels. This has exactly the MAC count and weight count of the
   transposed convolution (no MACs on inserted zeros). Files ``layerinfo.unet.l<i>u.upconv<j>``
   are placed after the encoder/decoder layer they follow (sort key: layer index, then suffix).

3. BERT-base attention (D12). The OptiPIM export has one 768x768 projection per block (Q) and
   writes A.V with the shape of Q.K^T. Added: K and V projections (``l<6b>k``, ``l<6b>v``, same
   shape as Q); A.V corrected to (12x128x128).(12x128x64); Q.K^T and A.V carry the attribute
   ``operands_are_activations = true`` so both operands are charged as inputs every inference.
"""
from __future__ import annotations

import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SUB = "single_layers/65536banks"


def _write(path: str, text: str) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)


def _is_depthwise_name(model: str, base: str) -> bool:
    if model == "mobilenet_v2":
        if "_features_1_conv_0_0" in base:
            return True
        m = re.search(r"_features_(\d+)_conv_1_0\.mlir$", base)
        return bool(m and int(m.group(1)) >= 2)
    if model == "efficientnet_b0":
        if "_features_1_0_block_0_0" in base:
            return True
        m = re.search(r"_features_(\d+)_\d+_block_1_0\.mlir$", base)
        return bool(m and int(m.group(1)) >= 2)
    return False


_CONV_RE = re.compile(
    r"linalg\.conv_2d_nchw_fchw\s*\{([^}]*)\}\s*ins\((\S+),\s*(\S+)\s*:\s*tensor<(\d+)x(\d+)x(\d+)x(\d+)xf32>,\s*"
    r"tensor<(\d+)x(\d+)x(\d+)x(\d+)xf32>\)\s*outs\((\S+)\s*:\s*tensor<(\d+)x(\d+)x(\d+)x(\d+)xf32>\)\s*->\s*"
    r"tensor<[0-9x]+xf32>"
)


def fix_depthwise(model: str) -> int:
    n = 0
    for path in sorted(glob.glob(os.path.join(HERE, model, SUB, "*.mlir"))):
        base = os.path.basename(path)
        if not _is_depthwise_name(model, base):
            continue
        text = open(path, encoding="utf-8").read()
        if "linalg.depthwise_conv_2d_nchw_chw" in text:
            continue  # already fixed
        m = _CONV_RE.search(text)
        if not m:
            raise RuntimeError(f"no dense conv found in {path}")
        g = m.groups()
        attrs, a_in, a_f = g[0], g[1], g[2]
        n_, c, h, w = (int(x) for x in g[3:7])
        k, cf, r, s = (int(x) for x in g[7:11])
        a_out = g[11]
        n2, k2, p, q = (int(x) for x in g[12:16])
        if not (k == c == cf == k2 and r > 1 and s > 1):
            raise RuntimeError(f"{base}: not a square spatial conv (K={k}, C={c}, R={r})")
        new_op = (
            f"linalg.depthwise_conv_2d_nchw_chw {{{attrs}}} ins({a_in}, {a_f} : "
            f"tensor<{n_}x{c}x{h}x{w}xf32>, tensor<{c}x{r}x{s}xf32>) outs({a_out} : "
            f"tensor<{n2}x{k2}x{p}x{q}xf32>) -> tensor<{n2}x{k2}x{p}x{q}xf32>"
        )
        text = text[: m.start()] + new_op + text[m.end():]
        # the filter constant: CxCxRxS -> CxRxS
        text = text.replace(f"tensor<{c}x{c}x{r}x{s}xf32>", f"tensor<{c}x{r}x{s}xf32>")
        _write(path, text)
        n += 1
    return n


_UNET_UPCONV = [  # (insert after layer index, C_in, K_out, H_in)
    (9, 512, 256, 14),
    (11, 256, 128, 28),
    (13, 128, 64, 56),
    (15, 64, 32, 112),
]


def add_unet_upconvs() -> int:
    n = 0
    for j, (after, c, k, h) in enumerate(_UNET_UPCONV):
        path = os.path.join(HERE, "unet", SUB, f"layerinfo.unet.l{after}u.upconv{j}.linalg.mlir")
        if os.path.exists(path):
            continue
        kk = 4 * k  # s*s phases of a k=2, s=2 transposed convolution
        text = (
            "module attributes {torch.debug_module_name = \"ConvTranspose2d\"} {\n"
            f"  func.func @forward(%arg0: tensor<1x{c}x{h}x{h}xf32>) -> tensor<1x{kk}x{h}x{h}xf32> {{\n"
            "    %cst = arith.constant 0.000000e+00 : f32\n"
            f"    %cst_0 = arith.constant dense<1.000000e+00> : tensor<{kk}x{c}x1x1xf32>\n"
            f"    %0 = tensor.empty() : tensor<1x{kk}x{h}x{h}xf32>\n"
            f"    %1 = linalg.fill ins(%cst : f32) outs(%0 : tensor<1x{kk}x{h}x{h}xf32>) -> tensor<1x{kk}x{h}x{h}xf32>\n"
            f"    %2 = linalg.conv_2d_nchw_fchw {{dilations = dense<1> : vector<2xi64>, num_banks = 65536 : i32, "
            f"strides = dense<1> : vector<2xi64>, transposed_conv = \"ConvTranspose2d({c},{k},k=2,s=2) polyphase\"}} "
            f"ins(%arg0, %cst_0 : tensor<1x{c}x{h}x{h}xf32>, tensor<{kk}x{c}x1x1xf32>) outs(%1 : tensor<1x{kk}x{h}x{h}xf32>) "
            f"-> tensor<1x{kk}x{h}x{h}xf32>\n"
            f"    return %2 : tensor<1x{kk}x{h}x{h}xf32>\n"
            "  }\n}\n"
        )
        _write(path, text)
        n += 1
    return n


def fix_bert() -> int:
    d = os.path.join(HERE, "bert", SUB)
    n = 0
    for b in range(12):
        q_path = os.path.join(d, f"layerinfo.bert.l{6*b}.fc{6*b}.linalg.mlir")
        qk_path = os.path.join(d, f"layerinfo.bert.l{6*b+1}.fc{6*b+1}.linalg.mlir")
        av_path = os.path.join(d, f"layerinfo.bert.l{6*b+2}.fc{6*b+2}.linalg.mlir")
        q_text = open(q_path, encoding="utf-8").read()
        assert "tensor<1x768x768xf32>" in q_text, q_path
        for tag in ("k", "v"):
            p = os.path.join(d, f"layerinfo.bert.l{6*b}{tag}.fc{6*b}{tag}.linalg.mlir")
            if not os.path.exists(p):
                _write(p, q_text)
                n += 1
        for p in (qk_path, av_path):
            t = open(p, encoding="utf-8").read()
            if "operands_are_activations" not in t:
                t = t.replace("linalg.batch_matmul {", "linalg.batch_matmul {operands_are_activations = true, ", 1)
                _write(p, t)
                n += 1
        t = open(av_path, encoding="utf-8").read()
        if "12x128x128xf32>, tensor<12x128x64xf32>) outs" not in t:
            # A (12x128x128) . V (12x128x64) -> 12x128x64
            t = t.replace("tensor<12x64x128xf32>", "tensor<12x128x64xf32>")  # V and its copy
            t = t.replace("%arg0: tensor<12x128x64xf32>", "%arg0: tensor<12x128x128xf32>")
            t = t.replace("ins(%arg0, %1 : tensor<12x128x64xf32>,", "ins(%arg0, %1 : tensor<12x128x128xf32>,")
            t = t.replace("tensor<12x128x128xf32>) -> tensor<12x128x128xf32>", "tensor<12x128x64xf32>) -> tensor<12x128x64xf32>")
            t = t.replace("-> tensor<12x128x128xf32> {", "-> tensor<12x128x64xf32> {")
            t = t.replace("%0 = tensor.empty() : tensor<12x128x128xf32>", "%0 = tensor.empty() : tensor<12x128x64xf32>")
            t = t.replace("outs(%0 : tensor<12x128x128xf32>)", "outs(%0 : tensor<12x128x64xf32>)")
            t = t.replace("outs(%2 : tensor<12x128x128xf32>)", "outs(%2 : tensor<12x128x64xf32>)")
            t = t.replace("return %3 : tensor<12x128x128xf32>", "return %3 : tensor<12x128x64xf32>")
            t = t.replace("@batch_matmul_12x128x64x128", "@batch_matmul_12x128x128x64")
            _write(av_path, t)
            n += 1
    return n


if __name__ == "__main__":
    print("mobilenet_v2 depthwise:", fix_depthwise("mobilenet_v2"))
    print("efficientnet_b0 depthwise:", fix_depthwise("efficientnet_b0"))
    print("unet upconvs:", add_unet_upconvs())
    print("bert:", fix_bert())
    sys.exit(0)
