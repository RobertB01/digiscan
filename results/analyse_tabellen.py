"""Tabelvisualisaties van de nulmeting: thema's (rijen) x bouw (kolommen).

Maakt twee PNG's:
  - tabel_themas_bouw.png: gemiddelde score per thema per bouw (totaal)
  - tabel_gemiddeld_bouw.png: gemiddelden over alles per bouw (ik, school, totaal)

Gebruik:  python analyse_tabellen.py
"""
import json
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

HIER = Path(__file__).parent

THEMAS = [
    "Visie en koers",
    "Bekwaamheid en zelfvertrouwen",
    "Lespraktijk en didactiek",
    "Inhoudelijke dekking",
    "Randvoorwaarden en ondersteuning",
    "Ontwikkeling, evaluatie en borging",
]
BOUWEN = ["Onderbouw", "Middenbouw", "Bovenbouw", "Anders"]

scans = pd.read_csv(HIER / "scans_rows.csv")
scans = scans[scans["bouw"].isin(BOUWEN)]

def thema_matrix(kolom):
    m = pd.DataFrame(scans[kolom].map(json.loads).tolist(), columns=THEMAS)
    m["bouw"] = scans["bouw"].values
    return m

totaal = thema_matrix("scores")
ik = thema_matrix("individual_scores")
school = thema_matrix("school_scores")

n_per_bouw = scans["bouw"].value_counts()

# Sequentieel: licht naar donker blauw, in lijn met de nulmeting-kleur
cmap = LinearSegmentedColormap.from_list("blauw", ["#EFF6FF", "#1E88E5"])

def teken_tabel(df, titel, bestand, hoogte):
    """df: rijen = labels, kolommen = BOUWEN, waarden 1-10."""
    fig, ax = plt.subplots(figsize=(9.5, hoogte))
    ax.set_axis_off()
    nr, nk = df.shape
    # Kleurbereik over de hele tabel zodat cellen vergelijkbaar zijn
    vmin, vmax = df.values.min() - 0.5, df.values.max() + 0.5
    for j, kol in enumerate(df.columns):
        ax.text(j + 0.5, nr + 0.35, kol,
                ha="center", va="center", fontsize=10, color="#111827", weight="bold")
    for i, (label, rij) in enumerate(df.iterrows()):
        y = nr - 1 - i
        ax.text(-0.15, y + 0.5, label, ha="right", va="center",
                fontsize=10, color="#374151")
        for j, kol in enumerate(df.columns):
            w = rij[kol]
            t = (w - vmin) / (vmax - vmin)
            kleur = cmap(t)
            ax.add_patch(plt.Rectangle((j + 0.03, y + 0.06), 0.94, 0.88,
                                       facecolor=kleur, edgecolor="none"))
            ax.text(j + 0.5, y + 0.5, f"{w:.1f}", ha="center", va="center",
                    fontsize=11, color="white" if t > 0.55 else "#111827")
    ax.set_xlim(-4.2, nk)
    ax.set_ylim(-0.1, nr + 1)
    ax.set_title(titel, fontsize=12, color="#111827", pad=14, x=0.28)
    fig.tight_layout()
    fig.savefig(HIER / bestand, dpi=150, facecolor="white", bbox_inches="tight")
    print(f"Opgeslagen: {bestand}")

# Tabel 1: per thema per bouw (totaalscore = ik en school samen)
t1 = totaal.groupby("bouw").mean().T[BOUWEN]
teken_tabel(t1, "Gemiddelde score per thema per bouw (schaal 1-10)",
            "tabel_themas_bouw.png", 3.6)

# Tabel 2: gemiddelde over alle thema's per bouw, uitgesplitst naar perspectief
t2 = pd.DataFrame({
    "Ik (individueel)": ik.groupby("bouw").mean().mean(axis=1),
    "School (als team)": school.groupby("bouw").mean().mean(axis=1),
}).T[BOUWEN]
teken_tabel(t2, "Gemiddelde over alle thema's per bouw (schaal 1-10)",
            "tabel_gemiddeld_bouw.png", 1.9)

print()
print(t1.round(2).to_string())
print()
print(t2.round(2).to_string())
