"""Presentatieslide (16:9 PNG) voor het thema Visie en koers, per bouw,
met scores ik/school en een gekozen quote uit de open antwoorden.

Gebruik:  python slide_visie.py   ->  slide_visie.png
"""
import json
import textwrap
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

HIER = Path(__file__).parent
THEMA_IDX = 0  # Visie en koers
BLAUW, TEAL, INKT, GRIJS = "#1E88E5", "#26A69A", "#111827", "#6B7280"

# Letterlijke quotes uit extra_answer; […] markeert weggelaten tekst
QUOTES = {
    "Onderbouw": "Weinig beeld van wat speelt bij oudere kinderen, toch vooral bezig in onze 1/2 bubbel.",
    "Middenbouw": "Ik denk dat wij al veel doen, maar niet altijd bewust mee bezig zijn. […]",
    "Bovenbouw": "[…] het zit vaak wel verwerkt in losse lessen (Blink) […] maar er is nog geen samenhangend geheel waarbij we zekerstellen dat we alles doen.",
    "Anders": "Ik vind het wel heel fijn dat we dit traject zijn gestart zodat we nu gericht aan DG gaan werken.",
}

scans = pd.read_csv(HIER / "scans_rows.csv")
bouwen = [b for b in ["Onderbouw", "Middenbouw", "Bovenbouw", "Anders"]
          if b in scans["bouw"].unique()]

def visie_score(kolom, bouw):
    sel = scans[scans["bouw"] == bouw][kolom].map(json.loads).tolist()
    return pd.DataFrame(sel).mean().iloc[THEMA_IDX]

fig = plt.figure(figsize=(16, 9), facecolor="white")

fig.text(0.055, 0.915, "Visie en koers", fontsize=34, fontweight="bold", color=BLAUW)

breedte = 0.21
for i, bouw in enumerate(bouwen):
    x = 0.055 + i * (breedte + 0.022)
    n = (scans["bouw"] == bouw).sum()
    ik = visie_score("individual_scores", bouw)
    school = visie_score("school_scores", bouw)

    # kaart
    kaart = plt.Rectangle((x, 0.16), breedte, 0.63, transform=fig.transFigure,
                          facecolor="#F8FAFC", edgecolor="#E5E7EB", linewidth=1.2,
                          zorder=1, clip_on=False)
    fig.add_artist(kaart)

    fig.text(x + breedte/2, 0.735, bouw, ha="center", fontsize=19,
             fontweight="bold", color=INKT)
    fig.text(x + breedte/2, 0.700, f"n = {n}", ha="center", fontsize=11, color=GRIJS)

    # scores
    fig.text(x + breedte*0.28, 0.615, f"{ik:.1f}", ha="center", fontsize=34,
             fontweight="bold", color=BLAUW)
    fig.text(x + breedte*0.28, 0.565, "ik", ha="center", fontsize=12, color=GRIJS)
    fig.text(x + breedte*0.72, 0.615, f"{school:.1f}", ha="center", fontsize=34,
             fontweight="bold", color=TEAL)
    fig.text(x + breedte*0.72, 0.565, "school", ha="center", fontsize=12, color=GRIJS)

    # mini-balkjes (schaal 0-10)
    for xc, waarde, kleur in [(0.28, ik, BLAUW), (0.72, school, TEAL)]:
        bx = x + breedte*xc - breedte*0.17
        fig.add_artist(plt.Rectangle((bx, 0.53), breedte*0.34, 0.012,
                       transform=fig.transFigure, facecolor="#E5E7EB", zorder=2))
        fig.add_artist(plt.Rectangle((bx, 0.53), breedte*0.34*waarde/10, 0.012,
                       transform=fig.transFigure, facecolor=kleur, zorder=3))

    # quote, handmatig gevouwen zodat hij binnen de kaart blijft
    fig.text(x + breedte*0.12, 0.465, "“", fontsize=38, color=BLAUW,
             fontweight="bold", ha="center")
    fig.text(x + breedte/2, 0.42, textwrap.fill(QUOTES[bouw], width=30),
             ha="center", va="top", fontsize=12.5, color=INKT, style="italic",
             linespacing=1.5)

uit = HIER / "slide_visie.png"
fig.savefig(uit, dpi=200, facecolor="white")
print(f"Opgeslagen: {uit}")
