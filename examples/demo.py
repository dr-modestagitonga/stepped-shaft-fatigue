"""Run the example, print the results and save the figure in docs/."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from stepped_shaft_fatigue import Steel, damage, fatigue_factor, fillet_kt

RED, INK, GREY = "#7b1931", "#1a1b1e", "#8a8d93"
plt.rcParams.update(
    {
        "axes.prop_cycle": plt.cycler(color=[RED, INK, GREY]),
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titlelocation": "left",
        "legend.frameon": False,
        "font.size": 10,
    }
)

steel = Steel(tensile_strength=700, strength_coefficient=1100, exponent=-0.09)
rng = np.random.default_rng(7)
history = 60 * rng.standard_normal(4000)  # nominal bending stress, MPa
radii = np.linspace(1, 10, 40)


def life(radius):
    kf = fatigue_factor(fillet_kt(60, 50, radius), radius, steel.tensile_strength)
    return 1 / damage(history, steel, kf)


for r in (1, 2, 4, 8):
    kt = fillet_kt(60, 50, r)
    kf = fatigue_factor(kt, r, steel.tensile_strength)
    print(f"fillet {r} mm: Kt {kt:.2f}, Kf {kf:.2f}, life {life(r):.3g} repeats of the history")
fig, axes = plt.subplots(1, 2, figsize=(9, 3.8))
axes[0].plot(history[:200], lw=1)
axes[0].set(xlabel="Reversal", ylabel="Nominal stress (MPa)", title="Part of the load history")
axes[1].semilogy(radii, [life(r) for r in radii])
axes[1].set(xlabel="Fillet radius (mm)", ylabel="Repeats to initiation")
axes[1].set_title("A larger fillet lengthens life")
out = Path(__file__).resolve().parents[1] / "docs" / "figure.png"
out.parent.mkdir(exist_ok=True)
fig.tight_layout()
fig.savefig(out, dpi=150)
