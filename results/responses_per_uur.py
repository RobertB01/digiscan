"""Staafgrafiek: aantal ingevulde scans per uur.

Gebruik:
  python responses_per_uur.py                          # alle data
  python responses_per_uur.py --van 2026-10-05         # vanaf datum/tijd
  python responses_per_uur.py --van "2026-10-05 08:00" --tot "2026-10-06 18:00"

Tijden zijn in Nederlandse tijd (Europe/Amsterdam); de CSV staat in UTC.
"""
import argparse
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

parser = argparse.ArgumentParser()
parser.add_argument("--csv", default=Path(__file__).parent / "scans_rows.csv")
parser.add_argument("--van", help="begin van het tijdvenster, bv. 2026-10-05 of '2026-10-05 08:00'")
parser.add_argument("--tot", help="einde van het tijdvenster (exclusief)")
args = parser.parse_args()

df = pd.read_csv(args.csv)
tijd = pd.to_datetime(df["created_at"], utc=True).dt.tz_convert("Europe/Amsterdam")

if args.van:
    tijd = tijd[tijd >= pd.Timestamp(args.van, tz="Europe/Amsterdam")]
if args.tot:
    tijd = tijd[tijd < pd.Timestamp(args.tot, tz="Europe/Amsterdam")]

if tijd.empty:
    raise SystemExit("Geen scans in het gekozen tijdvenster.")

per_uur = tijd.dt.floor("h").value_counts().sort_index()
# Lege uren opvullen met 0 zodat gaten zichtbaar zijn, maar alleen bij een
# venster tot 2 dagen — anders wordt de x-as onleesbaar lang
if per_uur.index.max() - per_uur.index.min() <= pd.Timedelta("48h"):
    per_uur = per_uur.reindex(pd.date_range(per_uur.index.min(), per_uur.index.max(),
                                            freq="h", tz="Europe/Amsterdam"), fill_value=0)

fig, ax = plt.subplots(figsize=(12, 4.5))
ax.bar(range(len(per_uur)), per_uur.values, width=0.72, color="#1E88E5", zorder=2)
ax.set_xticks(range(len(per_uur)))
ax.set_xticklabels([t.strftime("%d-%m %H:00") for t in per_uur.index],
                   rotation=60, ha="right", fontsize=8)
ax.set_ylabel("Aantal scans", color="#374151")
ax.set_title(f"Ingevulde scans per uur (totaal {per_uur.sum()})", color="#111827")
ax.yaxis.set_major_locator(plt.MaxNLocator(integer=True))
ax.grid(axis="y", color="#E5E7EB", zorder=0)
for spine in ("top", "right", "left"):
    ax.spines[spine].set_visible(False)
ax.tick_params(colors="#6B7280")
fig.tight_layout()

uit = Path(__file__).parent / "responses_per_uur.png"
fig.savefig(uit, dpi=150)
print(f"Grafiek opgeslagen als {uit}")
print(per_uur[per_uur > 0].to_string())
