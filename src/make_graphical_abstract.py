#!/usr/bin/env python3
"""Graphical abstract (R1). Elsevier spec: >= 1328 x 531 px (w x h), readable at 13 x 5 cm.
Wording follows the revised text: no governance combination is sufficient for resilience in both windows;
slow recovery (fragility) goes with different combinations in each window; Durban = lock-in fragility in a
port that was not exposed to the rerouting; measured exposure is neither necessary nor sufficient.
Usage: python3 src/make_graphical_abstract.py OUTDIR ["headline text"]"""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
HEAD = sys.argv[2] if len(sys.argv) > 2 else "Does governance help explain how quickly a container port recovers from a shock?"
plt.rcParams.update({"font.family": "DejaVu Sans"})
fig = plt.figure(figsize=(13, 5), dpi=200); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 13); ax.set_ylim(0, 5); ax.axis("off")
NAVY, ORG, BLU, GREY = "#1B2A3A", "#B35806", "#2166AC", "#4A5563"

def box(x, y, w, h, fc, ec, lw=1.2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", fc=fc, ec=ec, lw=lw))

ax.text(0.3, 4.62, HEAD, fontsize=15.5, fontweight="bold", color=NAVY, va="center")
ax.text(0.3, 4.2, "22 container ports · five governance conditions as of end-2019 (C1 regulatory autonomy, C2 ownership hybridity, C3 coordination density,\n"
        "C4 compound lock-in, C5 social-value integration) · fuzzy-set QCA · IMF PortWatch container vessel calls",
        fontsize=9.6, color=GREY, va="center", linespacing=1.35)

# column 1: design
box(0.3, 0.45, 3.4, 3.3, "#F3F5F7", "#C9CDD2")
ax.text(2.0, 3.45, "Two shocks, two windows", fontsize=12, fontweight="bold", color=NAVY, ha="center")
ax.text(0.5, 3.05, "COVID-19 demand collapse", fontsize=10.5, fontweight="bold", color=NAVY, va="top")
ax.text(0.5, 2.78, "1 January–30 September 2020", fontsize=10, color=NAVY, va="top")
ax.text(0.5, 2.35, "Red Sea rerouting", fontsize=10.5, fontweight="bold", color=NAVY, va="top")
ax.text(0.5, 2.08, "19 November 2023–18 November 2024", fontsize=10, color=NAVY, va="top")
ax.text(0.5, 1.6, "Outcome: resilience loss = depth × half-life\nof the fall in container vessel calls\n(ratio to the same week of the reference year),\ncalibrated from 0 (fragile) to 1 (resilient)",
        fontsize=9, color=GREY, va="top", linespacing=1.3)

# column 2: resilience
box(3.95, 0.45, 2.75, 3.3, "#EEF4FA", BLU)
ax.text(5.32, 3.45, "Quick recovery (resilience)", fontsize=12, fontweight="bold", color=BLU, ha="center")
ax.text(5.32, 2.55, "No combination\nis sufficient\nin both windows", fontsize=14, fontweight="bold", color=NAVY, ha="center", va="center", linespacing=1.2)
ax.text(5.32, 1.72, "The fastest-recovering ports were\ngoverned in very different ways:\nconsistent with equifinality,\nnot proof of it.\nOne combination passes in the\nRed Sea window only.",
        fontsize=9, color=GREY, ha="center", va="top", linespacing=1.3)

# column 3: fragility
box(6.95, 0.45, 5.75, 3.3, "#FBF1E8", ORG)
ax.text(9.82, 3.45, "Slow recovery (fragility): different in each window", fontsize=12, fontweight="bold", color=ORG, ha="center")
ax.text(7.15, 3.0, "COVID-19 window", fontsize=10.5, fontweight="bold", color=NAVY)
ax.text(7.15, 2.68, "~C1 · C2 · ~C3 · ~C4 · ~C5", fontsize=11, family="DejaVu Sans Mono", color=NAVY)
ax.text(7.15, 2.4, "privatized ports with\nministry-controlled authorities\n(four ports)\nconsistency 0.844, PRI 0.731;\nclose to the thresholds",
        fontsize=9, color=GREY, va="top", linespacing=1.3)
ax.text(10.05, 3.0, "Red Sea window", fontsize=10.5, fontweight="bold", color=NAVY)
ax.text(10.05, 2.68, "~C1 · ~C2 · ~C3 · C4 · C5", fontsize=11, family="DejaVu Sans Mono", color=NAVY)
ax.text(10.05, 2.4, "compound lock-in in a state-run\nport that was not exposed to the\nrerouting (Durban; one port)\nconsistency 0.990, PRI 0.964",
        fontsize=9, color=GREY, va="top", linespacing=1.3)
ax.plot([7.15, 12.5], [1.2, 1.2], color="#E3C7AE", lw=0.8)
ax.text(9.82, 0.82, "Measured exposure to a shock is neither necessary nor sufficient for fragility.\n"
        "The two windows differ in circumstances, not in a combination suited to each shock.",
        fontsize=9.3, color=NAVY, ha="center", va="center", style="italic", linespacing=1.35)
ax.text(12.7, 0.14, "~ = condition absent;   · = and", fontsize=8, color=GREY, ha="right")
fig.savefig(f"{OUT}/Graphical_Abstract_R1.png", dpi=200); fig.savefig(f"{OUT}/Graphical_Abstract_R1.pdf")
print("ok")
