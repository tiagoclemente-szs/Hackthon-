"""
update_min_prices.py
Reads min_prices_sirius.csv (downloaded from Sirius special_prices table) and enriches
upcoming_gaps.json with min_price, min_price_origin, min_price_inserter, min_price_infinite.

CSV columns (from Sirius query):
  id_seazone  → property code
  start_date  → YYYY-MM-DD (inclusive)
  end_date    → YYYY-MM-DD (exclusive — actual end is end_date - 1 day, same convention as Sheets)
  price       → min price in R$
  type        → "Mínimo" (we use all rows since we filtered at query time)
  origin      → email address of the inserter

Email → origin classification:
  tiago.clemente@* or bruno.espindola@* → "Proprietario"
  all other emails                       → "RM"

min_price_inserter: email prefix (e.g. "victor.guindani") shown in dashboard
"""
import csv
import json
import os
from datetime import date

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE, "orphan-dashboard", "public", "data")
CSV_PATH = os.path.join(BASE, "min_prices_sirius.csv")

def get_inserter(email: str) -> str:
    return email.split("@")[0].strip()

# ── Load min prices from CSV ──────────────────────────────────────────────────
print("Loading min_prices_sirius.csv...")

if not os.path.exists(CSV_PATH):
    print(f"ERROR: {CSV_PATH} not found.")
    print("Re-run the Sirius query and save the output as min_prices_sirius.csv in the hackthon/ folder.")
    exit(1)

# id_seazone → list of {start, end_exclusive, value, origin, inserter}
pmin_map: dict[str, list] = {}

skipped = 0
loaded = 0

with open(CSV_PATH, newline="", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    fieldnames = reader.fieldnames or []
    print(f"  Columns found: {fieldnames}")

    for row in reader:
        iid       = row.get("id_seazone", "").strip()
        start_str = row.get("start_date", "").strip()
        end_str   = row.get("end_date", "").strip()
        price_str = row.get("price", "").strip()
        email     = row.get("origin", "").strip()

        if not iid or not start_str or not end_str or not price_str:
            skipped += 1
            continue

        try:
            start_date = date.fromisoformat(start_str)
            end_date_exclusive = date.fromisoformat(end_str)  # actual end = end_date - 1 day
            value = round(float(price_str))
        except (ValueError, TypeError):
            skipped += 1
            continue

        inserter = get_inserter(email)

        if iid not in pmin_map:
            pmin_map[iid] = []
        pmin_map[iid].append({
            "start":         start_date,
            "end_exclusive": end_date_exclusive,
            "value":         value,
            "inserter":      inserter,
        })
        loaded += 1

print(f"  {loaded} pmin entries loaded ({skipped} skipped)")
print(f"  {len(pmin_map)} unique listings with pmin")

# ── Load upcoming gaps ────────────────────────────────────────────────────────
print("Loading upcoming_gaps.json...")
gaps_path = os.path.join(DATA_DIR, "upcoming_gaps.json")
with open(gaps_path, encoding="utf-8") as f:
    gaps = json.load(f)
print(f"  {len(gaps)} gaps loaded")

# ── Enrich gaps with pmin ─────────────────────────────────────────────────────
print("Enriching gaps with min price data...")

matched = 0
infinite = 0

INFINITE_THRESHOLD = date(2027, 1, 1)  # end date beyond this = "pmin infinito" (proprietário insatisfeito)

for gap in gaps:
    iid      = gap["property_code"]
    gap_date = date.fromisoformat(gap["gap_start"])

    entries = pmin_map.get(iid, [])
    active  = None

    for entry in entries:
        # Active if: start <= gap_date < end_exclusive
        if entry["start"] <= gap_date < entry["end_exclusive"]:
            if active is None or entry["value"] > active["value"]:
                active = entry  # take highest on overlap (data error — handle gracefully)

    if active:
        is_infinite = active["end_exclusive"] >= INFINITE_THRESHOLD
        gap["min_price"]          = active["value"]
        gap["min_price_origin"]   = None   # origin not reliable from Sirius — see update_min_prices.py
        gap["min_price_inserter"] = active["inserter"]
        gap["min_price_infinite"] = is_infinite
        matched += 1
        if is_infinite:
            infinite += 1
    else:
        gap["min_price"]          = None
        gap["min_price_origin"]   = None
        gap["min_price_inserter"] = None
        gap["min_price_infinite"] = False

print(f"  {matched}/{len(gaps)} gaps with active pmin")
print(f"  {infinite} with 'pmin infinito' (end date >= 2027)")

# ── Save updated JSON ─────────────────────────────────────────────────────────
with open(gaps_path, "w", encoding="utf-8") as f:
    json.dump(gaps, f, ensure_ascii=False, separators=(",", ":"))

file_kb = os.path.getsize(gaps_path) // 1024
print(f"\nSaved: {gaps_path} ({file_kb} KB)")
print("Done! Now run: python scripts/build_recommendations.py && cd orphan-dashboard && vercel --prod")
