"""Word-document met alle resultaten: per stelling per bouw het gemiddelde,
plus een totaal-spindiagram per bouw (4 stuks, ook los als PNG).

Maakt: resultaten_per_vraag.docx en spin_<bouw>.png (4x)

Gebruik:  python resultaten_word.py
"""
import json
import re
from math import pi
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.table import WD_TABLE_ALIGNMENT

HIER = Path(__file__).parent
BOUWEN = ["Onderbouw", "Middenbouw", "Bovenbouw", "Anders"]
BLAUW = "#1E88E5"

THEMAS = [
    "Visie en koers",
    "Bekwaamheid en zelfvertrouwen",
    "Lespraktijk en didactiek",
    "Inhoudelijke dekking",
    "Randvoorwaarden en ondersteuning",
    "Ontwikkeling, evaluatie en borging",
]
SPIN_LABELS = [
    "Visie en\nkoers",
    "Bekwaamheid en\nzelfvertrouwen",
    "Lespraktijk en\ndidactiek",
    "Inhoudelijke\ndekking",
    "Randvoorwaarden en\nondersteuning",
    "Ontwikkeling,\nevaluatie en borging",
]

scans = pd.read_csv(HIER / "scans_rows.csv")
responses = pd.read_csv(HIER / "responses_rows.csv")
responses = responses.merge(scans[["id", "bouw"]], left_on="scan_id", right_on="id")

# Stellingteksten en thema per vraag uit index.html
html = (HIER.parent / "index.html").read_text(encoding="utf-8")
stellingen = {int(m[0]): m[1] for m in re.findall(r'\{ id: (\d+), tekst: "(.*?)", type:', html)}
vraag_thema = responses.groupby("question_id")["theme_id"].first()

# Gemiddelde per vraag per bouw (antwoordschaal 1-5)
per_vraag = (responses.groupby(["question_id", "bouw"])["score"].mean()
             .unstack("bouw")[BOUWEN])

# --- Spindiagrammen: totaalscore per thema, 1 per bouw ---
spin_bestanden = {}
for bouw in BOUWEN:
    sel = scans[scans["bouw"] == bouw]
    waarden = pd.DataFrame(sel["scores"].map(json.loads).tolist()).mean().tolist()
    hoeken = [n / 6 * 2 * pi for n in range(6)]
    fig, ax = plt.subplots(figsize=(7.5, 7.5), subplot_kw={"projection": "polar"})
    fig.suptitle(f"{bouw} (schaal 1-10)", fontsize=15, color="#111827", y=0.97)
    ax.plot(hoeken + hoeken[:1], waarden + waarden[:1], color=BLAUW, linewidth=2.5, zorder=3)
    ax.fill(hoeken + hoeken[:1], waarden + waarden[:1], color=BLAUW, alpha=0.13, zorder=2)
    ax.scatter(hoeken, waarden, color=BLAUW, s=35, zorder=4)
    for hoek, w in zip(hoeken, waarden):
        ax.annotate(f"{w:.1f}", (hoek, w), textcoords="offset points",
                    xytext=(0, 14), ha="center", va="center", fontsize=12,
                    fontweight="600", color=BLAUW, zorder=5,
                    bbox=dict(boxstyle="round,pad=0.2", facecolor="white",
                              edgecolor="none", alpha=0.85))
    ax.set_theta_offset(pi / 2)
    ax.set_theta_direction(-1)
    ax.set_ylim(0, 10)
    ax.set_rgrids([2, 4, 6, 8, 10], angle=0, fontsize=8.5, color="#9CA3AF")
    ax.set_xticks(hoeken)
    ax.set_xticklabels(SPIN_LABELS, fontsize=10, color="#374151")
    ax.grid(color="#E5E7EB")
    ax.spines["polar"].set_color("#E5E7EB")
    fig.tight_layout(rect=[0, 0.02, 1, 0.94])
    uit = HIER / f"spin_{bouw.lower()}.png"
    fig.savefig(uit, dpi=200, facecolor="white")
    plt.close(fig)
    spin_bestanden[bouw] = uit
    print(f"Opgeslagen: {uit.name}")

# --- Word-document ---
doc = Document()
doc.styles["Normal"].font.name = "Calibri"
doc.styles["Normal"].font.size = Pt(10)

doc.add_heading("Resultaten nulmeting digitale geletterdheid", level=1)
doc.add_paragraph("Gemiddelde per stelling per bouw (antwoordschaal 1-5).")

for t_idx, thema in enumerate(THEMAS, start=1):
    doc.add_heading(thema, level=2)
    vragen = sorted(q for q, t in vraag_thema.items() if t == t_idx)
    tabel = doc.add_table(rows=1, cols=5)
    tabel.style = "Light Grid Accent 1"
    tabel.alignment = WD_TABLE_ALIGNMENT.LEFT
    kop = tabel.rows[0].cells
    for c, naam in zip(kop, ["Stelling"] + BOUWEN):
        c.text = naam
    tabel.columns[0].width = Inches(4.2)
    for qid in vragen:
        rij = tabel.add_row().cells
        rij[0].text = stellingen.get(qid, f"Stelling {qid}")
        for k, bouw in enumerate(BOUWEN, start=1):
            rij[k].text = f"{per_vraag.loc[qid, bouw]:.1f}"
    for r in tabel.rows:
        r.cells[0].width = Inches(4.2)
        for c in r.cells[1:]:
            c.width = Inches(0.85)

doc.add_page_break()
doc.add_heading("Totaalbeeld per bouw", level=2)
for bouw in BOUWEN:
    doc.add_picture(str(spin_bestanden[bouw]), width=Inches(4.6))

doc.save(HIER / "resultaten_per_vraag.docx")
print("Opgeslagen: resultaten_per_vraag.docx")
