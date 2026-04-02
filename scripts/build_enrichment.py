"""
build_enrichment.py
Processes competitor prices + gapper status CSVs into dashboard JSON files.
"""
import csv
import json
import os
from collections import defaultdict

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE, "orphan-dashboard", "public", "data")

# ── Competitor prices ─────────────────────────────────────────────────────────
# Input: id_seazone, date, p50, p25, p75, n_competitors
# Output: {id_seazone: {date_str: {p50, p25, p75, n}}}

comp_file = os.path.join(BASE, "competitor_prices_raw.csv")
comp_data: dict[str, dict] = defaultdict(dict)

with open(comp_file, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        iid = row["id_seazone"].strip()
        date = row["date"].strip()[:10]  # YYYY-MM-DD
        comp_data[iid][date] = {
            "p25": round(float(row["p25"]), 2) if row["p25"] else None,
            "p50": round(float(row["p50"]), 2) if row["p50"] else None,
            "p75": round(float(row["p75"]), 2) if row["p75"] else None,
            "n": int(row["n_competitors"]) if row["n_competitors"] else 0,
        }

out_comp = os.path.join(DATA_DIR, "competitor_prices.json")
with open(out_comp, "w", encoding="utf-8") as f:
    json.dump(comp_data, f, ensure_ascii=False, separators=(",", ":"))

print(f"competitor_prices.json: {len(comp_data)} listings, "
      f"{sum(len(v) for v in comp_data.values())} dates")

# ── Gapper status ─────────────────────────────────────────────────────────────
# Input: id_seazone, date, gap, min_stay, gapper, origin, applied
# Output: {id_seazone: {date_str: {gap, min_stay, gapper, origin}}}
# Keep only 1 row per (id_seazone, date) — the applied=Sim row with highest gapper value

gapper_file = os.path.join(BASE, "gapper_status_raw.csv")
gapper_data: dict[str, dict] = defaultdict(dict)

with open(gapper_file, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        iid = row["id_seazone"].strip()
        date = row["date"].strip()[:10]
        gapper_val = int(row["gapper"]) if row["gapper"] else 0
        existing = gapper_data[iid].get(date)
        # Prefer applied=Sim rows; among those, keep the one with highest gapper value
        if existing is None or gapper_val > existing.get("gapper", 0):
            gapper_data[iid][date] = {
                "gap": int(row["gap"]) if row["gap"] else None,
                "min_stay": float(row["min_stay"]) if row["min_stay"] else None,
                "gapper": gapper_val,
                "origin": row["origin"].strip(),
            }

out_gapper = os.path.join(DATA_DIR, "gapper_status.json")
with open(out_gapper, "w", encoding="utf-8") as f:
    json.dump(gapper_data, f, ensure_ascii=False, separators=(",", ":"))

print(f"gapper_status.json: {len(gapper_data)} listings, "
      f"{sum(len(v) for v in gapper_data.values())} dates")

# ── Stats ─────────────────────────────────────────────────────────────────────
# How many gap dates have competitor data available?
# Read gaps.json to cross-reference
gaps_file = os.path.join(DATA_DIR, "gaps.json")
with open(gaps_file, encoding="utf-8") as f:
    gaps = json.load(f)

enriched_count = 0
for g in gaps:
    prop = g.get("property_code", "")
    gap_start = (g.get("gap_start") or "")[:10]
    if prop in comp_data and gap_start in comp_data[prop]:
        enriched_count += 1

print(f"\nCross-reference: {enriched_count}/{len(gaps)} gaps have competitor price data")
print("Done.")
