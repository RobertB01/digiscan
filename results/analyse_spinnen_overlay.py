"""Spindiagrammen per bouw met ik en school over elkaar heen (overlay).

Leest results/scans_rows.csv en maakt analyse_spinnen_overlay.png — één rij
met per bouw een spin waarin beide perspectieven samen staan. Schaal 1-10.

Gebruik:  python analyse_spinnen_overlay.py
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
BOUW_VOLGORDE = ["Onderbouw", "Middenbouw", "Bovenbouw", "Anders"]
REEKSEN = [("Ik (individueel)", "individual_scores", "#1E88E5"),
           ("School (als team)", "school_scores", "#26A69A")]

scans = pd.read_csv(HIER / "scans_rows.csv")

def thema_gemiddelden(kolom, bouw):
    sel = scans[scans["bouw"] == bouw][kolom].map(json.loads).tolist()
    return pd.DataFrame(sel).mean().tolist()

bouwen = [b for b in BOUW_VOLGORDE if b in scans["bouw"].unique()]
hoeken = [n / 6 * 2 * pi for n in range(6)]
hoeken_dicht = hoeken + hoeken[:1]

fig, axes = plt.subplots(1, len(bouwen), figsize=(5.4 * len(bouwen), 6.2),
                         subplot_kw={"projection": "polar"})
fig.suptitle("Nulmeting digitale geletterdheid — ik vs school per bouw (schaal 1-10)",
             fontsize=15, color="#111827", y=1.0)

for kol, bouw in enumerate(bouwen):
    ax = axes[kol] if len(bouwen) > 1 else axes
    n = (scans["bouw"] == bouw).sum()
    # ik-labels naar buiten, school-labels naar binnen, zodat ze elkaar niet raken
    for (label, kolom, kleur), offset in zip(REEKSEN, [14, -14]):
        waarden = thema_gemiddelden(kolom, bouw)
        waarden_dicht = waarden + waarden[:1]
        ax.plot(hoeken_dicht, waarden_dicht, color=kleur, linewidth=2,
                label=label, zorder=3)
        ax.fill(hoeken_dicht, waarden_dicht, color=kleur, alpha=0.13, zorder=2)
        ax.scatter(hoeken, waarden, color=kleur, s=20, zorder=4)
        for hoek, w in zip(hoeken, waarden):
            ax.annotate(f"{w:.1f}", (hoek, w), textcoords="offset points",
                        xytext=(0, offset), ha="center", va="center",
                        fontsize=9, fontweight="600", color=kleur, zorder=5,
                        bbox=dict(boxstyle="round,pad=0.15", facecolor="white",
                                  edgecolor="none", alpha=0.85))

    ax.set_theta_offset(pi / 2)
    ax.set_theta_direction(-1)
    ax.set_ylim(0, 10)
    ax.set_rgrids([2, 4, 6, 8, 10], angle=0, fontsize=7, color="#9CA3AF")
    ax.set_xticks(hoeken)
    ax.set_xticklabels(THEMAS, fontsize=8, color="#374151")
    ax.grid(color="#E5E7EB")
    ax.spines["polar"].set_color("#E5E7EB")
    ax.set_title(f"{bouw}  (n={n})", fontsize=12, color="#111827",
                 pad=24, fontweight="600")

handles, labels = (axes[0] if len(bouwen) > 1 else axes).get_legend_handles_labels()
fig.legend(handles, labels, loc="lower center", ncol=2, frameon=False, fontsize=11)

fig.tight_layout(rect=[0, 0.05, 1, 0.94])
uit = HIER / "analyse_spinnen_overlay.png"
fig.savefig(uit, dpi=200, facecolor="white")
print(f"Opgeslagen: {uit}")
