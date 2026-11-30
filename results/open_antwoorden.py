"""Open antwoorden (extra_answer) uit de nulmeting.

Maakt:
  - open_antwoorden.docx: alle letterlijke antwoorden onder elkaar
  - open_antwoorden_<categorie>.png: per type antwoord een afbeelding met de
    letterlijke citaten (tijd, vaardigheden, handvatten, rol)

Gebruik:  python open_antwoorden.py
"""
import textwrap
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
from docx import Document
from docx.shared import Pt, RGBColor

HIER = Path(__file__).parent
BLAUW, INKT, GRIJS = "#1E88E5", "#111827", "#6B7280"

scans = pd.read_csv(HIER / "scans_rows.csv")
antwoorden = scans[["bouw", "extra_answer"]].dropna().reset_index(drop=True)

# Categorie per antwoord (op volgorde van de CSV), handmatig toegekend
CATEGORIE = ["rol", "handvatten", "handvatten", "tijd", "vaardigheden",
             "vaardigheden", "handvatten", "handvatten", "vaardigheden", "rol",
             "tijd", "tijd", "handvatten", "vaardigheden", "tijd", "tijd",
             "vaardigheden", "rol"]
assert len(CATEGORIE) == len(antwoorden), "categorielijst past niet op de data"
antwoorden["categorie"] = CATEGORIE

TITELS = {
    "tijd": "Tijd",
    "vaardigheden": "Eigen vaardigheden en kennis",
    "handvatten": "Concrete handvatten en samenhang",
    "rol": "Rolgebonden opmerkingen",
}

# --- Word-bestand met alle letterlijke antwoorden ---
doc = Document()
stijl = doc.styles["Normal"]
stijl.font.name = "Calibri"
stijl.font.size = Pt(11)

kop = doc.add_heading("Open antwoorden nulmeting digitale geletterdheid", level=1)
p = doc.add_paragraph(f"{len(antwoorden)} van de {len(scans)} deelnemers vulden de open vraag in. "
                      "De antwoorden staan hieronder letterlijk, in de volgorde van de export.")
p.runs[0].font.color.rgb = RGBColor(0x6B, 0x72, 0x80)

for i, rij in antwoorden.iterrows():
    p = doc.add_paragraph()
    r = p.add_run(f"{i + 1}. [{rij['bouw']}]  ")
    r.bold = True
    r.font.color.rgb = RGBColor(0x1E, 0x88, 0xE5)
    p.add_run(rij["extra_answer"])

doc.save(HIER / "open_antwoorden.docx")
print("Opgeslagen: open_antwoorden.docx")

# --- Per categorie een afbeelding met de letterlijke citaten ---
for cat, groep in antwoorden.groupby("categorie"):
    regels = []
    for _, rij in groep.iterrows():
        tekst = textwrap.fill(rij["extra_answer"].replace("\n", " "), width=95)
        regels.append((rij["bouw"], tekst))

    totaal_regels = sum(t.count("\n") + 1 for _, t in regels)
    hoogte = 1.6 + len(regels) * 0.75 + totaal_regels * 0.28
    fig = plt.figure(figsize=(12, hoogte), facecolor="white")
    fig.text(0.05, 1 - 0.55 / hoogte, TITELS[cat], fontsize=22,
             fontweight="bold", color=BLAUW)

    y = 1 - 1.25 / hoogte
    for bouw, tekst in regels:
        fig.text(0.05, y, "“", fontsize=24, color=BLAUW, fontweight="bold", va="top")
        fig.text(0.085, y - 0.01 / hoogte, tekst, fontsize=12.5, color=INKT,
                 style="italic", va="top", linespacing=1.45)
        n_regels = tekst.count("\n") + 1
        y -= (n_regels * 0.28 + 0.22) / hoogte
        fig.text(0.085, y, bouw, fontsize=10.5, color=GRIJS, va="top")
        y -= 0.5 / hoogte

    uit = HIER / f"open_antwoorden_{cat}.png"
    fig.savefig(uit, dpi=200, facecolor="white", bbox_inches="tight")
    plt.close(fig)
    print(f"Opgeslagen: {uit.name}")
