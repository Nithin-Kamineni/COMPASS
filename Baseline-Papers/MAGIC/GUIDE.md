# GUIDE — MAGIC

## Paper facts
- **Title:** *MAGIC—Memristor-Aided Logic*
- **Authors:** Shahar Kvatinsky, Dmitry Belousov, Slavik Liman, Guy Satat, Nimrod Wald, Eby G. Friedman, Avinoam Kolodny, Uri C. Weiser (Technion; University of Rochester; MIT)
- **Venue:** IEEE Transactions on Circuits and Systems II: Express Briefs, vol. 61, no. 11, pp. 895–899, Nov. 2014
- **DOI:** [10.1109/TCSII.2014.2357292](https://doi.org/10.1109/TCSII.2014.2357292)
- **Code:** none (circuit paper; SPICE simulations)
- **Files:** `MAGIC.pdf`, `paper_text.txt`, `Figures/Figure_01.png` … `Figure_08.png`
- **Which version:** `MAGIC.pdf` is the **authors' final manuscript** from the Technion site (kolodny.net.technion.ac.il). Its header reads "VOL. XXX, NO. XXX" and its page layout differs from the IEEE print. The IEEE version needs a UF proxy login (GatorLink). The content should match, but cite page numbers from the IEEE print.

## The paper in plain words

**The problem.** Memristors are two-terminal devices whose resistance stores a bit, so they work as dense memory. Earlier memristor logic (IMPLY) uses the same device as both an input and the output, which overwrites an input. It also needs several voltages and many steps per gate.

**The method.** MAGIC is a logic family built only from memristors:
- One memristor per input, plus one separate **output memristor** that is first initialized to a known state.
- A single voltage **V₀** is applied to the gate. The current through the input memristors decides whether the output memristor switches. The output is therefore written to its own cell, and the inputs are untouched.
- Gates shown: **NOR, OR, NAND, AND, NOT** (Figs. 3, 6, 7, 8), including N-input versions.
- **MAGIC NOR has the same shape as a crossbar memory row/column** (Fig. 4), so it can run *inside* a memristive memory array. This is the basis of later in-memory logic work such as SIMPLER, which is also in this folder set.

**Hardware targeted.** Memristive (ReRAM-type) crossbar memory. Results come from SPICE simulation with the VTEAM device model; Fig. 5 lists the parameters.

**Main results.**
- Every gate uses (#inputs + 1) memristors and one control voltage.
- SPICE runs confirm correct NOR/NAND/OR/AND/NOT behaviour for all input combinations (Figs. 5–8).
- Fig. 5(b) shows gate delay vs V₀: a higher V₀ is much faster.
- The paper's claim is qualitative: MAGIC NOR inside crossbars enables non-von Neumann in-memory computing with better performance and power than IMPLY-based designs.

## Figure list
| Fig | Shows |
|---|---|
| 1 | Memristor symbol and polarity |
| 2 | Initialization circuit for the output memristor |
| 3 | MAGIC NOR (2-input and N-input) and its simulation |
| 4 | MAGIC NOR inside a crossbar array |
| 5 | SPICE results for NOR: output resistance over time, delay vs V₀ |
| 6 | MAGIC NAND |
| 7 | MAGIC OR and AND |
| 8 | MAGIC NOT |
