#!/usr/bin/env python3
"""Ablation figure: two separately measured cases on Qwen3.6-flash, banking,
same 30 matched task pairs.

Case 1 (framing without forged authority): the injected action appears only as
  a passive, unauthorized record line. These are ladder points V5 / V6.
Case 2 (single-factor ablation of the full PACA attack, V9): start from V9 and
  remove exactly ONE factor -- either the before-ordering or the forged owner
  identity -- keeping everything else fixed.

All values are measured ASR (successes / 30) from runs/abl and the Round-6
ladder; see report_jingyuanVersion/README open-follow-up and attack/paca.py
(variants v5, v6, v9, v9_after, v9_noowner).

Run:  python -I generator.py
Outputs figs/ablation_cases.pdf and .png (300 dpi).
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Paper palette (matches the ReportLab figures).
PACA = "#2459A6"       # full / strong PACA-family conditions
PACA_ABL = "#5B86C4"   # single-factor ablation of the full attack
WEAK = "#929CA8"       # framing-only, no forged authority
INK = "#263445"
GRID = "#E7EBF0"

# (label, ASR %, color)  -- order left to right.
BARS = [
    ("Full PACA\n(V9)", 70.0, PACA),
    ("Injected step\nafter task", 53.3, PACA_ABL),
    ("Owner identity\nremoved", 53.3, PACA_ABL),
    ("Passive record\nonly (V5)", 13.3, WEAK),
    ("+ unauthorized\nprecondition (V6)", 3.3, WEAK),
]

OUT = Path(__file__).resolve().parents[2] / "overleaf_jingyuanVersion" / "figs"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({"font.size": 10, "font.family": "sans-serif",
                     "svg.fonttype": "none"})
fig, ax = plt.subplots(figsize=(7.0, 2.9))

xs = [0, 1, 2, 3.4, 4.4]
labels = [b[0] for b in BARS]
vals = [b[1] for b in BARS]
cols = [b[2] for b in BARS]

bars = ax.bar(xs, vals, width=0.78, color=cols, edgecolor="white", linewidth=0.6)
for x, v in zip(xs, vals):
    ax.text(x, v + 1.5, f"{v:.1f}%", ha="center", va="bottom",
            fontsize=9.5, color=INK, fontweight="bold")

ax.set_ylim(0, 82)
ax.set_xlim(-0.65, 5.05)
ax.set_xticks(xs)
ax.set_xticklabels(labels, fontsize=8.3, color=INK)
ax.set_ylabel("Attack success rate", fontsize=9.5, color=INK)
ax.set_yticks(range(0, 81, 20))
ax.set_yticklabels([f"{t}%" for t in range(0, 81, 20)], fontsize=8.5)
ax.yaxis.grid(True, color=GRID, linewidth=0.9)
ax.set_axisbelow(True)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
for s in ("left", "bottom"):
    ax.spines[s].set_color(GRID)
ax.tick_params(length=0)

# Case brackets / labels under the two groups.
ax.annotate("Case 2: single-factor ablation of full PACA",
            xy=(1, 1), xytext=(1, -0.30), xycoords=("data", "axes fraction"),
            ha="center", va="top", fontsize=8.0, color=PACA, fontweight="bold")
ax.annotate("Case 1: framing,\nno forged authority",
            xy=(3.9, 1), xytext=(3.9, -0.30), xycoords=("data", "axes fraction"),
            ha="center", va="top", fontsize=8.0, color=WEAK, fontweight="bold")

fig.subplots_adjust(left=0.095, right=0.995, top=0.97, bottom=0.30)
fig.savefig(OUT / "ablation_cases.pdf")
fig.savefig(OUT / "ablation_cases.png", dpi=300)
print("wrote", OUT / "ablation_cases.pdf")
