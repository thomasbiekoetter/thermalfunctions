"""Creates the figure of tanh_sinh.tex with the comparison to CosmoTransitions.

Needs the Python packages pythermalfunctions and cosmoTransitions.
"""

import warnings

import matplotlib.pyplot as plt
import numpy as np
from cosmoTransitions import finiteT
from pythermalfunctions import jexact, jspline

# Integration warnings of cosmoTransitions for y < 0
warnings.filterwarnings("ignore")

plt.rcParams.update({
    "font.family": "serif", "mathtext.fontset": "cm", "font.size": 9,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "0.5", "xtick.color": "0.3", "ytick.color": "0.3"})
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
# Dots with a white edge, on top of the lines
DOTS = dict(ls="none", marker="o", ms=5, mfc=AQUA, mec="white", mew=0.7,
            zorder=5)


def evaluate(func, y):
    return np.array([func(float(v)) for v in y])


y = np.linspace(-60, 20, 801)
# Avoid y = 0, where dJb/dy has a cusp
y = y[np.abs(y) > 1e-6]

fig, axes = plt.subplots(3, 2, figsize=(6.2, 5.9), sharex=True)
for col, n in enumerate("bf"):
    ax_j, ax_d, ax_e = axes[:, col]
    j = evaluate(getattr(jexact, f"J{n}"), y)
    dj = evaluate(getattr(jspline, f"dJ{n}_spline"), y)
    j_exact = getattr(finiteT, f"J{n}_exact2")(y)
    j_spline = getattr(finiteT, f"J{n}_spline")(y)
    dj_spline = getattr(finiteT, f"J{n}_spline")(y, 1)
    # cosmoTransitions has dJ/dx with x = sqrt(y), only for y > 0
    y_pos = y[y > 0]
    x_pos = np.sqrt(y_pos)
    dj_exact = getattr(finiteT, f"dJ{n}_exact")(x_pos) / (2 * x_pos)

    ax_j.plot(y, j, color=BLUE, lw=2, label="thermalfunctions")
    ax_j.plot(y[::40], j_exact[::40],
              label="CosmoTransitions, direct integration", **DOTS)
    ax_j.plot(y, j_spline, color=ORANGE, lw=1.2, ls="--",
              label="CosmoTransitions, spline")
    ax_d.plot(y, dj, color=BLUE, lw=2)
    ax_d.plot(y_pos[9::40], dj_exact[9::40], **DOTS)
    ax_d.plot(y, dj_spline, color=ORANGE, lw=1.2, ls="--")
    ax_e.semilogy(y, np.maximum(np.abs(j_spline - j), 1e-17),
                  color=ORANGE, lw=1.2, ls="--")
    ax_e.semilogy(y, np.maximum(np.abs(j_exact - j), 1e-17),
                  color=AQUA, lw=1)

    ax_j.set_title(rf"$J_{n}(y)$", loc="left", fontsize=10)
    ax_d.set_title(rf"$\mathrm{{d}}J_{n}/\mathrm{{d}}y$", loc="left",
                   fontsize=10)
    ax_e.set_title(rf"$|\Delta J_{n}|$ to thermalfunctions", loc="left",
                   fontsize=10)
    ax_e.set_ylim(1e-17, 1e3)
    ax_e.set_yticks([1e-15, 1e-10, 1e-5, 1])
    ax_e.set_xlabel(r"$y = m^2 / T^2$")
    ax_e.set_xlim(-60, 20)

    y_min = getattr(finiteT, f"_x{n}min")
    for ax in axes[:, col]:
        ax.axvline(y_min, color="0.6", lw=0.8, ls=":", zorder=0)

    print(f"J{n}: largest differences to thermalfunctions")
    above = y > y_min
    print(f"  direct, all y:      {np.max(np.abs(j_exact - j)):.1e}")
    print(f"  direct, y > y_min:  {np.max(np.abs(j_exact - j)[above]):.1e}")
    print(f"  spline, y > y_min:  {np.max(np.abs(j_spline - j)[above]):.1e}")
    diff = np.abs(dj_exact - dj[y > 0])
    print(f"  derivative direct, y > 0: {np.max(diff):.1e}")
    print(f"  derivative, same y: {np.max(np.abs(dj_spline - dj)[above]):.1e}")

fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="upper center",
           ncol=3, frameon=False, fontsize=8, columnspacing=1.2)
for handle in fig.legends[0].get_lines():
    handle.set_linewidth(2)
    if handle.get_marker() == "o":
        # Shown as a line in the bottom row
        handle.set(linestyle="-", color=AQUA, mfc=AQUA, mec="white")
fig.tight_layout(rect=(0, 0, 1, 0.96))
fig.savefig("comparison_figure.pdf")
