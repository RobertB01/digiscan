"""Spindiagrammen (radar) per bouw: individueel boven, school eronder.

Leest results/scans_rows.csv en maakt analyse_spinnen.png — een grid met per
bouw een kolom en per perspectief (ik / school) een rij. Schaal 1-10, zelfde
themanamen als de nulmeting. Scores komen rechtstreeks uit de export.

Gebruik:  python analyse_spinnen.py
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
KLEUREN = {"Ik (individueel)": "#1E88E5", "School (als team)": "#26A69A"}

scans = pd.read_csv(HIER / "scans_rows.csv")

def thema_gemiddelden(kolom, bouw):
    sel = scans[scans["bouw"] == bouw][kolom].map(json.loads).tolist()
    return pd.DataFrame(sel).mean().tolist()

bouwen = [b for b in BOUW_VOLGORDE if b in scans["bouw"].unique()]
hoeken = [n / 6 * 2 * pi for n in range(6)]
hoeken_dicht = hoeken + hoeken[:1]

fig, axes = plt.subplots(2, len(bouwen), figsize=(5.2 * len(bouwen), 10.5),
                         subplot_kw={"projection": "polar"})
fig.suptitle("Nulmeting digitale geletterdheid — gemiddelde per thema (schaal 1-10)",
             fontsize=15, color="#111827", y=0.99)

for kol, bouw in enumerate(bouwen):
    n = (scans["bouw"] == bouw).sum()
    for rij, (label, kolom) in enumerate([("Ik (individueel)", "individual_scores"),
                                          ("School (als team)", "school_scores")]):
        ax = axes[rij][kol] if len(bouwen) > 1 else axes[rij]
        waarden = thema_gemiddelden(kolom, bouw)
        waarden_dicht = waarden + waarden[:1]
        kleur = KLEUREN[label]

        ax.plot(hoeken_dicht, waarden_dicht, color=kleur, linewidth=2, zorder=3)
        ax.fill(hoeken_dicht, waarden_dicht, color=kleur, alpha=0.18, zorder=2)
        ax.scatter(hoeken, waarden, color=kleur, s=22, zorder=4)
        for hoek, w in zip(hoeken, waarden):
            ax.annotate(f"{w:.1f}", (hoek, w), textcoords="offset points",
                        xytext=(0, 9), ha="center", fontsize=8, color="#374151")

        ax.set_theta_offset(pi / 2)       # eerste thema bovenaan
        ax.set_theta_direction(-1)        # met de klok mee
        ax.set_ylim(0, 10)
        ax.set_rgrids([2, 4, 6, 8, 10], angle=0, fontsize=7, color="#9CA3AF")
        ax.set_xticks(hoeken)
        ax.set_xticklabels(THEMAS, fontsize=8, color="#374151")
        ax.grid(color="#E5E7EB")
        ax.spines["polar"].set_color("#E5E7EB")
        ax.set_title(f"{bouw} — {label}  (n={n})", fontsize=11,
                     color=kleur, pad=22, fontweight="600")

fig.tight_layout(rect=[0, 0, 1, 0.96])
uit = HIER / "analyse_spinnen.png"
fig.savefig(uit, dpi=200, facecolor="white")
print(f"Opgeslagen: {uit}")
