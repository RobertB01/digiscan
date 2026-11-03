"""Eén groot spindiagram voor de hele school: ik vs school, alle bouwen samen.

Leest results/scans_rows.csv en maakt analyse_spin_totaal.png. Schaal 1-10.

Gebruik:  python analyse_spin_totaal.py
"""
import json
from math import pi
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

HIER = Path(__file__).parent

THEMAS = [
    "Visie en\nkoers",
    "Bekwaamheid en\nzelfvertrouwen",
    "Lespraktijk en\ndidactiek",
    "Inhoudelijke\ndekking",
    "Randvoorwaarden en\nondersteuning",
    "Ontwikkeling,\nevaluatie en borging",
]
REEKSEN = [("Ik (individueel)", "individual_scores", "#1E88E5"),
           ("School (als team)", "school_scores", "#26A69A")]

scans = pd.read_csv(HIER / "scans_rows.csv")
hoeken = [n / 6 * 2 * pi for n in range(6)]
hoeken_dicht = hoeken + hoeken[:1]

fig, ax = plt.subplots(figsize=(10, 10), subplot_kw={"projection": "polar"})
fig.suptitle(f"Nulmeting digitale geletterdheid — hele school (n={len(scans)}, schaal 1-10)",
             fontsize=16, color="#111827", y=0.97)

for (label, kolom, kleur), offset in zip(REEKSEN, [16, -16]):
    waarden = pd.DataFrame(scans[kolom].map(json.loads).tolist()).mean().tolist()
    waarden_dicht = waarden + waarden[:1]
    ax.plot(hoeken_dicht, waarden_dicht, color=kleur, linewidth=2.5, label=label, zorder=3)
    ax.fill(hoeken_dicht, waarden_dicht, color=kleur, alpha=0.13, zorder=2)
    ax.scatter(hoeken, waarden, color=kleur, s=35, zorder=4)
    for hoek, w in zip(hoeken, waarden):
        ax.annotate(f"{w:.1f}", (hoek, w), textcoords="offset points",
                    xytext=(0, offset), ha="center", va="center",
                    fontsize=13, fontweight="600", color=kleur, zorder=5,
                    bbox=dict(boxstyle="round,pad=0.2", facecolor="white",
                              edgecolor="none", alpha=0.85))

ax.set_theta_offset(pi / 2)
ax.set_theta_direction(-1)
ax.set_ylim(0, 10)
ax.set_rgrids([2, 4, 6, 8, 10], angle=0, fontsize=9, color="#9CA3AF")
ax.set_xticks(hoeken)
ax.set_xticklabels(THEMAS, fontsize=11, color="#374151")
ax.grid(color="#E5E7EB")
ax.spines["polar"].set_color("#E5E7EB")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.06), ncol=2,
          frameon=False, fontsize=13)

fig.tight_layout(rect=[0, 0.03, 1, 0.94])
uit = HIER / "analyse_spin_totaal.png"
fig.savefig(uit, dpi=200, facecolor="white")
print(f"Opgeslagen: {uit}")
