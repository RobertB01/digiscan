"""Basisanalyse van de nulmeting-resultaten, in de stijl van de nulmeting zelf.

Leest results/scans_rows.csv en results/responses_rows.csv en maakt:
  - gemiddelde totaalscore + niveau, en per bouw
  - gemiddelde per thema (totaal, ik-perspectief, school-perspectief)
  - verdeling van aanbevolen routes
  - hoogst en laagst scorende stellingen (teksten uit index.html)
  - grafieken: analyse_themas.png en analyse_bouw.png

Gebruik:  python analyse.py
"""
import json
import re
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

HIER = Path(__file__).parent

THEMAS = [
    "Visie en koers",
    "Bekwaamheid en zelfvertrouwen",
    "Lespraktijk en didactiek",
    "Inhoudelijke dekking",
    "Randvoorwaarden en ondersteuning",
    "Ontwikkeling, evaluatie en borging",
]
THEMA_KLEUREN = ["#1E88E5", "#26A69A", "#FBC02D", "#1E88E5", "#26A69A", "#FBC02D"]
BOUW_VOLGORDE = ["Onderbouw", "Middenbouw", "Bovenbouw", "Anders"]

# Dezelfde niveaulabels als de nulmeting (schaal 1-10)
def niveau(score):
    if score <= 3.6: return "Nog niet"
    if score <= 5.2: return "Ad hoc"
    if score <= 6.8: return "In ontwikkeling"
    if score <= 8.4: return "Meestal zichtbaar"
    return "Stevig ingebed"

# Stellingteksten uit index.html zodat de rapportage dezelfde bewoording gebruikt
def laad_stellingen():
    html = (HIER.parent / "index.html").read_text(encoding="utf-8")
    return {int(m[0]): m[1] for m in re.findall(r'\{ id: (\d+), tekst: "(.*?)", type:', html)}

scans = pd.read_csv(HIER / "scans_rows.csv")
responses = pd.read_csv(HIER / "responses_rows.csv")
stellingen = laad_stellingen()

print(f"=== Nulmeting basisanalyse — {len(scans)} ingevulde scans ===\n")

# --- Totaalscore ---
print(f"Gemiddelde totaalscore: {scans['overall_score'].mean():.2f}  "
      f"({niveau(scans['overall_score'].mean())})")
print(f"Spreiding: min {scans['overall_score'].min():.2f} — max {scans['overall_score'].max():.2f}\n")

# --- Per bouw ---
per_bouw = (scans.groupby("bouw")["overall_score"]
            .agg(aantal="count", gemiddeld="mean", laagste="min", hoogste="max")
            .reindex([b for b in BOUW_VOLGORDE if b in scans["bouw"].unique()]))
per_bouw["niveau"] = per_bouw["gemiddeld"].map(niveau)
print("--- Totaalscore per bouw ---")
print(per_bouw.round(2).to_string(), "\n")

# --- Per thema (uit de opgeslagen score-kolommen, niet herberekend) ---
def thema_matrix(kolom):
    return pd.DataFrame(scans[kolom].map(json.loads).tolist(), columns=THEMAS)

totaal = thema_matrix("scores")
ik = thema_matrix("individual_scores")
school = thema_matrix("school_scores")

per_thema = pd.DataFrame({
    "totaal": totaal.mean(),
    "ik (individueel)": ik.mean(),
    "school (als team)": school.mean(),
})
per_thema["verschil ik-school"] = per_thema["ik (individueel)"] - per_thema["school (als team)"]
per_thema["niveau"] = per_thema["totaal"].map(niveau)
print("--- Gemiddelde per thema (schaal 1-10) ---")
print(per_thema.round(2).to_string(), "\n")

# --- Per thema per bouw ---
totaal_bouw = totaal.assign(bouw=scans["bouw"].values).groupby("bouw").mean()
totaal_bouw = totaal_bouw.reindex([b for b in BOUW_VOLGORDE if b in totaal_bouw.index])
print("--- Gemiddelde per thema per bouw ---")
print(totaal_bouw.round(2).to_string(), "\n")

# --- Routes ---
print("--- Aanbevolen routes ---")
print(scans["recommended_route"].value_counts().sort_index()
      .rename_axis("route").rename("aantal").to_string(), "\n")

# --- Stellingen (antwoorden 1-5) ---
per_stelling = responses.groupby("question_id")["score"].mean().sort_values()
def toon(reeks, kop):
    print(kop)
    for qid, gem in reeks.items():
        print(f"  {gem:.2f}  [{qid}] {stellingen.get(qid, '?')}")
    print()
toon(per_stelling.head(5), "--- 5 laagst scorende stellingen (gem. 1-5) ---")
toon(per_stelling.tail(5).iloc[::-1], "--- 5 hoogst scorende stellingen (gem. 1-5) ---")

# --- Grafiek 1: per thema, ik vs school ---
fig, ax = plt.subplots(figsize=(11, 5))
x = range(len(THEMAS))
b = 0.38
ax.bar([i - b/2 for i in x], per_thema["ik (individueel)"], width=b - 0.04,
       color="#1E88E5", label="Ik (individueel)", zorder=2)
ax.bar([i + b/2 for i in x], per_thema["school (als team)"], width=b - 0.04,
       color="#26A69A", label="School (als team)", zorder=2)
ax.set_xticks(list(x))
ax.set_xticklabels([t.replace(" en ", " en\n") for t in THEMAS], fontsize=8.5)
ax.set_ylim(0, 10)
ax.set_ylabel("Gemiddelde score (1-10)", color="#374151")
ax.set_title(f"Gemiddelde per thema — ik vs school (n={len(scans)})", color="#111827")
ax.legend(frameon=False)
ax.grid(axis="y", color="#E5E7EB", zorder=0)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.tick_params(colors="#6B7280")
fig.tight_layout()
fig.savefig(HIER / "analyse_themas.png", dpi=150)

# --- Grafiek 2: totaalscore per bouw ---
fig, ax = plt.subplots(figsize=(7, 4.5))
kleuren = dict(zip(BOUW_VOLGORDE, ["#1E88E5", "#26A69A", "#FBC02D", "#9CA3AF"]))
ax.bar(per_bouw.index, per_bouw["gemiddeld"], width=0.6,
       color=[kleuren[bw] for bw in per_bouw.index], zorder=2)
for i, (bw, rij) in enumerate(per_bouw.iterrows()):
    ax.text(i, rij["gemiddeld"] + 0.15, f'{rij["gemiddeld"]:.1f} (n={int(rij["aantal"])})',
            ha="center", fontsize=9, color="#374151")
ax.set_ylim(0, 10)
ax.set_ylabel("Gemiddelde totaalscore (1-10)", color="#374151")
ax.set_title("Totaalscore per bouw", color="#111827")
ax.grid(axis="y", color="#E5E7EB", zorder=0)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.tick_params(colors="#6B7280")
fig.tight_layout()
fig.savefig(HIER / "analyse_bouw.png", dpi=150)

print("Grafieken opgeslagen: analyse_themas.png en analyse_bouw.png")
