#!/usr/bin/env python3
"""Typical-characteristics plot for the datasheet: post-layout VCO frequency versus
control voltage for the four bands (typical corner), from pex_vco_sweep.txt and
pex_force_sweep.txt (FORCE_UP end point at ICP = 7).  Above the last point of each band
the ring stops.  Writes ../../docs/images/vco_tuning.png."""
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "docs", "images", "vco_tuning.png")

# categorical slots 1-4 (validated: adjacent CVD dE >= 11.8 on white); lines are direct-labeled
COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600"]
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"

pts = {b: [] for b in range(4)}
for line in open(os.path.join(HERE, "pex_vco_sweep.txt")):
    m = re.match(r"typical\s+27C 3.3V band=(\d) VDD-vc=([\d.]+)\s+f_vco=\s*([\d.]+) MHz", line)
    if m:
        pts[int(m[1])].append((float(m[2]), float(m[3]) / 1e3))

clamp = {}   # FORCE_UP end point at ICP = 7: the highest frequency the loop can reach (Vc clamp)
for line in open(os.path.join(HERE, "pex_force_sweep.txt")):
    m = re.match(r"typical\s+27C 3.3V band=(\d) ICP= 7 CLAMP_DIS=0\s+FORCE_UP: f_vco=\s*([\d.]+) MHz.*VDD-vc ([\d.]+)",
                 line)
    if m:
        clamp[int(m[1])] = (float(m[3]), float(m[2]) / 1e3)
vsg_clamp = sum(v[0] for v in clamp.values()) / len(clamp)

fig, ax = plt.subplots(figsize=(7.2, 4.4), dpi=150)
ax.axvspan(vsg_clamp, 3.35, color="#f2f2f2", zorder=0, lw=0)
ax.text(vsg_clamp + 0.03, 0.12, "beyond the Vc clamp:\nreached only with\nCLAMP_DIS = 1", color=INK2,
        fontsize=8, va="bottom")
for b in range(4):
    x, y = zip(*sorted(pts[b]))
    ax.plot(x, y, color=COLORS[b], lw=2, marker="o", ms=5, zorder=3,
            markeredgecolor="white", markeredgewidth=1)
    cx, cy = clamp[b]
    ax.plot([cx], [cy], marker="D", ms=6, color=COLORS[b], markeredgecolor="white",
            markeredgewidth=1, zorder=4)
    ax.annotate(f"band {b}", (x[-1], y[-1]), xytext=(6, 0), textcoords="offset points",
                va="center", fontsize=9, color=INK)
ax.plot([], [], ls="none", marker="D", ms=6, color=INK2, label="FORCE_UP end point (clamp, ICP = 7)")
ax.plot([], [], ls="none", marker="o", ms=5, color=INK2, label="swept control voltage")

ax.set_xlim(1.1, 3.35)
ax.set_ylim(0, 1.7)
ax.set_xlabel("Vsg = VDD - Vc  (V)", color=INK)
ax.set_ylabel("f_vco  (GHz)", color=INK)
ax.set_title("VCO tuning, post-layout, typical corner (27 C, 3.3 V)", color=INK, fontsize=11,
             loc="left")
ax.grid(True, color=GRID, lw=0.8)
ax.set_axisbelow(True)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
for s in ("left", "bottom"):
    ax.spines[s].set_color("#bbbbbb")
ax.tick_params(colors=INK2)
ax.legend(loc="upper left", frameon=False, fontsize=8, labelcolor=INK2)
fig.tight_layout()
fig.savefig(OUT)
try:   # palette PNG keeps the datasheet images within the 1 MB budget
    from PIL import Image
    Image.open(OUT).convert("RGB").quantize(64, dither=Image.Dither.NONE).save(OUT, optimize=True)
except ImportError:
    pass
print("wrote", os.path.normpath(OUT), os.path.getsize(OUT), "bytes; mean clamp Vsg %.2f V" % vsg_clamp)
