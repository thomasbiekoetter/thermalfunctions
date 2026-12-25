"""Creates the figure of tanh_sinh.tex."""

import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({
    "font.family": "serif", "mathtext.fontset": "cm", "font.size": 9,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "0.5", "xtick.color": "0.3", "ytick.color": "0.3"})
BLUE = "#2a78d6"
YSQ = -100.0
STEP = 1 / 16
NUM = 56


def integrand(x, zsq):
    z = np.sqrt(np.abs(zsq))
    with np.errstate(all="ignore"):
        return x**2 * np.where(
            zsq < 0, np.log(np.abs(2 * np.sin(z / 2))), np.log(-np.expm1(-z)))


a = np.sqrt(-YSQ)
x1 = np.sqrt(-YSQ - (2 * np.pi)**2)
x2 = a

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.3, 2.5))

x = np.linspace(0, 15, 6001)
ax1.plot(x, integrand(x, x**2 + YSQ), color=BLUE, lw=1.5)
ax1.axhline(0, color="0.8", lw=0.8, zorder=0)
for xs, label in ((x1, r"$\theta=2\pi$"), (x2, r"$\theta=0$")):
    ax1.axvline(xs, color="0.5", lw=0.8, ls="--", zorder=0)
    ax1.text(xs, 78, label, ha="center", va="bottom", color="0.2")
ax1.set_xlim(0, 15)
ax1.set_ylim(-300, 75)
ax1.set_xlabel(r"$x$")
ax1.set_title(r"(a) integrand $f(x)$", loc="left", fontsize=9, pad=18)

t = np.arange(-NUM, NUM + 1) * STEP
s = np.pi / 2 * np.sinh(t)
dist = (x2 - x1) / (1 + np.exp(2 * np.abs(s)))
left = t < 0
xt = np.where(left, x1 + dist, x2 - dist)
zsq = np.where(
    left, x1**2 - a**2 + dist * (x1 + xt), -dist * (x2 + xt))
g = (x2 - x1) * np.pi / 4 * np.cosh(t) / np.cosh(s)**2 * integrand(xt, zsq)
ax2.axhline(0, color="0.8", lw=0.8, zorder=0)
ax2.plot(t, g, color=BLUE, lw=0.8)
ax2.plot(t, g, "o", color=BLUE, ms=2.5)
ax2.set_xlim(-3.6, 3.6)
ax2.set_xlabel(r"$t$")
ax2.set_title(
    r"(b) $g(t)$ for the part between them", loc="left", fontsize=9, pad=18)

fig.tight_layout(w_pad=2)
fig.savefig("tanh_sinh_figure.pdf")
