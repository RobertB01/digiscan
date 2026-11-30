"""Eén groot Word-rapport met alles bij elkaar:
  - tabellen (thema x bouw, gemiddelde per bouw)
  - gemiddelde per stelling per bouw (alle 60 stellingen)
  - spinnenwebben per bouw en overige grafieken (landscape waar breed)
  - open antwoorden letterlijk, met de categorie-afbeeldingen

Maakt: rapport_totaal.docx

Gebruik:  python rapport_totaal.py  (draai eerst analyse_tabellen.py,
resultaten_word.py en open_antwoorden.py zodat de PNG's bestaan)
"""
import re
from pathlib import Path

import pandas as pd
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.section import WD_SECTION, WD_ORIENT

HIER = Path(__file__).parent
BOUWEN = ["Onderbouw", "Middenbouw", "Bovenbouw", "Anders"]
THEMAS = [
    "Visie en koers",
    "Bekwaamheid en zelfvertrouwen",
    "Lespraktijk en didactiek",
    "Inhoudelijke dekking",
    "Randvoorwaarden en ondersteuning",
    "Ontwikkeling, evaluatie en borging",
]

scans = pd.read_csv(HIER / "scans_rows.csv")
responses = pd.read_csv(HIER / "responses_rows.csv")
responses = responses.merge(scans[["id", "bouw"]], left_on="scan_id", right_on="id")
html = (HIER.parent / "index.html").read_text(encoding="utf-8")
stellingen = {int(m[0]): m[1] for m in re.findall(r'\{ id: (\d+), tekst: "(.*?)", type:', html)}
vraag_thema = responses.groupby("question_id")["theme_id"].first()
per_vraag = (responses.groupby(["question_id", "bouw"])["score"].mean()
             .unstack("bouw")[BOUWEN])
antwoorden = scans[["bouw", "extra_answer"]].dropna().reset_index(drop=True)

doc = Document()
doc.styles["Normal"].font.name = "Calibri"
doc.styles["Normal"].font.size = Pt(10)

def sectie(landscape):
    s = doc.add_section(WD_SECTION.NEW_PAGE)
    wil = WD_ORIENT.LANDSCAPE if landscape else WD_ORIENT.PORTRAIT
    if s.orientation != wil:
        s.orientation = wil
        s.page_width, s.page_height = s.page_height, s.page_width
    return s

def afbeelding(pad, breedte):
    doc.add_picture(str(HIER / pad), width=Inches(breedte))

# --- Titel en tabellen ---
doc.add_heading("Nulmeting digitale geletterdheid: alle resultaten", level=1)
doc.add_paragraph(f"{len(scans)} ingevulde scans (Onderbouw 8, Middenbouw 8, Bovenbouw 8, Anders 4).")
doc.add_heading("Gemiddelden per thema en per bouw", level=2)
afbeelding("tabel_themas_bouw.png", 6.5)
afbeelding("tabel_gemiddeld_bouw.png", 6.5)

# --- Spinnenwebben per bouw ---
doc.add_heading("Totaalbeeld per bouw (spinnenwebben)", level=2)
for b in BOUWEN:
    afbeelding(f"spin_{b.lower()}.png", 4.6)

# --- Overige grafieken, landscape ---
sectie(landscape=True)
doc.add_heading("Grafieken", level=2)
for png, breedte in [("analyse_themas.png", 9.0), ("analyse_bouw.png", 7.0),
                     ("analyse_spin_totaal.png", 6.5), ("analyse_spinnen.png", 9.0),
                     ("analyse_spinnen_overlay.png", 9.0), ("slide_visie.png", 9.0),
                     ("responses_per_uur.png", 9.0)]:
    if (HIER / png).exists():
        afbeelding(png, breedte)

# --- Per stelling per bouw, landscape voor bredere tabellen ---
sectie(landscape=True)
doc.add_heading("Gemiddelde per stelling per bouw (antwoordschaal 1-5)", level=2)
for t_idx, thema in enumerate(THEMAS, start=1):
    doc.add_heading(thema, level=3)
    tabel = doc.add_table(rows=1, cols=5)
    tabel.style = "Light Grid Accent 1"
    for c, naam in zip(tabel.rows[0].cells, ["Stelling"] + BOUWEN):
        c.text = naam
    for qid in sorted(q for q, t in vraag_thema.items() if t == t_idx):
        rij = tabel.add_row().cells
        rij[0].text = stellingen.get(qid, f"Stelling {qid}")
        for k, b in enumerate(BOUWEN, start=1):
            rij[k].text = f"{per_vraag.loc[qid, b]:.1f}"
    for r in tabel.rows:
        r.cells[0].width = Inches(6.3)
        for c in r.cells[1:]:
            c.width = Inches(0.9)

# --- Open antwoorden ---
sectie(landscape=False)
doc.add_heading("Open antwoorden (letterlijk)", level=2)
doc.add_paragraph(f"{len(antwoorden)} van de {len(scans)} deelnemers vulden de open vraag in.")
for i, rij in antwoorden.iterrows():
    p = doc.add_paragraph()
    r = p.add_run(f"{i + 1}. [{rij['bouw']}]  ")
    r.bold = True
    r.font.color.rgb = RGBColor(0x1E, 0x88, 0xE5)
    p.add_run(rij["extra_answer"])

doc.add_heading("Open antwoorden per type", level=2)
for png in ["open_antwoorden_tijd.png", "open_antwoorden_vaardigheden.png",
            "open_antwoorden_handvatten.png", "open_antwoorden_rol.png"]:
    afbeelding(png, 6.5)

doc.save(HIER / "rapport_totaal.docx")
print("Opgeslagen: rapport_totaal.docx")
