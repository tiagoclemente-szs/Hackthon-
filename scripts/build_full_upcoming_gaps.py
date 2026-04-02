"""
build_full_upcoming_gaps.py
Rebuilds upcoming_gaps.json for April–July 2026 using all available data.
Merges the April raw CSVs with the May–Jul raw CSVs.

Input files (in hackthon/ root):
  - gapper_status_raw.csv        (April 2026)
  - gapper_status_may_jul.csv    (May–July 2026)
  - competitor_prices_raw.csv    (April 2026)
  - competitor_prices_may_jul.csv (May–July 2026)
  - current_prices_raw.csv       (April 2026)
  - current_prices_may_jul.csv   (May–July 2026)
"""
import csv
import json
import os
from collections import defaultdict
from datetime import date as ddate, timedelta

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE, "orphan-dashboard", "public", "data")

MARKUP_AIRBNB = 1.19


def load_csv_files(*paths):
    """Load and concatenate multiple CSV files (all must have same headers)."""
    rows = []
    for path in paths:
        if not os.path.exists(path):
            print(f"WARNING: file not found: {path}")
            continue
        with open(path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                rows.append(row)
    return rows


def build_recommendation(gap_size, gapper_val, origin, min_stay, sz_price,
                          sz_price_airbnb, p25, p50, p75, price_vs_market, price_diff_pct):
    """Generate action label + details based on data."""
    actions = []
    primary_action = "review"
    action_label = "Revisar"

    min_stay_blocking = (
        min_stay and min_stay > gap_size and gapper_val == 0
    )
    min_stay_reduced = gapper_val > 0 and "Gapper" in (origin or "")

    if min_stay_blocking:
        actions.append({
            "type": "min_stay",
            "label": f"Reduzir estadia mínima para {gap_size} noite{'s' if gap_size > 1 else ''}",
            "detail": f"Estadia mínima atual de {int(min_stay)}n bloqueia o gap",
            "priority": 1,
        })
        primary_action = "reduce_min_stay"
        action_label = f"Reduzir min. estadia → {gap_size}n"

    elif min_stay_reduced:
        if price_vs_market == "above_p75" and price_diff_pct:
            target = round(p50) if p50 else None
            actions.append({
                "type": "price_reduction",
                "label": f"Reduzir preço para R${target}/noite (P50 do mercado)",
                "detail": f"Preço atual {price_diff_pct:+.0f}% acima da mediana. Gapper já ativo.",
                "priority": 1,
            })
            primary_action = "reduce_price"
            action_label = f"Reduzir preço → R${target}/n"
        elif price_vs_market == "above_p50" and price_diff_pct:
            discount_airbnb = round(sz_price_airbnb * 0.88) if sz_price_airbnb else None
            actions.append({
                "type": "ota_discount",
                "label": "Ativar desconto Airbnb Última Hora (12%)",
                "detail": f"Preço {price_diff_pct:+.0f}% acima do mercado. Desconto → R${discount_airbnb}/n.",
                "priority": 1,
            })
            primary_action = "ota_discount"
            action_label = "Ativar desconto última hora"
        else:
            actions.append({
                "type": "monitor",
                "label": "Preço competitivo — aguardar reserva",
                "detail": "Sistema já aplicou gapper e preço está dentro do mercado.",
                "priority": 2,
            })
            primary_action = "monitor"
            action_label = "Aguardar (preço ok)"
    else:
        if price_vs_market == "above_p75" and p50:
            target = round(p50)
            actions.append({
                "type": "price_reduction",
                "label": f"Reduzir preço para R${target}/noite",
                "detail": f"Preço {price_diff_pct:+.0f}% acima do P75. Aplicar desconto urgente.",
                "priority": 1,
            })
            primary_action = "reduce_price"
            action_label = f"Reduzir preço → R${target}/n"
        elif p50 and sz_price_airbnb:
            actions.append({
                "type": "ota_discount",
                "label": "Ativar desconto Airbnb Última Hora (12%)",
                "detail": f"P50 concorrentes: R${round(p50)}/n. Desconto melhora competitividade.",
                "priority": 1,
            })
            primary_action = "ota_discount"
            action_label = "Ativar desconto última hora"
        else:
            actions.append({
                "type": "check_system",
                "label": "Verificar configurações no Sapron",
                "detail": "Sem dados de concorrentes disponíveis. Verificar manualmente.",
                "priority": 2,
            })
            primary_action = "check_system"
            action_label = "Verificar Sapron"

    if primary_action != "ota_discount" and price_vs_market in ("above_p50", "above_p75"):
        booking_discount = round(sz_price_airbnb * 0.90) if sz_price_airbnb else None
        actions.append({
            "type": "booking_genius",
            "label": "Ativar Booking Genius 10%",
            "detail": f"Preço após desconto: R${booking_discount}/n" if booking_discount else "",
            "priority": 2,
        })

    return {
        "primary_action": primary_action,
        "action_label": action_label,
        "actions": actions,
    }


# ── Load competitor prices (id_seazone → date → {p25,p50,p75,n}) ─────────────
print("Loading competitor prices...")
comp_data: dict[str, dict] = defaultdict(dict)
for row in load_csv_files(
    os.path.join(BASE, "competitor_prices_raw.csv"),
    os.path.join(BASE, "competitor_prices_may_jul.csv"),
):
    iid = row["id_seazone"].strip()
    date = row["date"].strip()[:10]
    comp_data[iid][date] = {
        "p25": round(float(row["p25"]), 2) if row.get("p25") else None,
        "p50": round(float(row["p50"]), 2) if row.get("p50") else None,
        "p75": round(float(row["p75"]), 2) if row.get("p75") else None,
        "n": int(row["n_competitors"]) if row.get("n_competitors") else 0,
    }
print(f"  Loaded {sum(len(v) for v in comp_data.values())} competitor price entries")

# ── Load current Seazone prices (id_seazone → date → price) ──────────────────
print("Loading current prices...")
seazone_prices: dict[str, dict] = defaultdict(dict)
for row in load_csv_files(
    os.path.join(BASE, "current_prices_raw.csv"),
    os.path.join(BASE, "current_prices_may_jul.csv"),
):
    iid = row["id_seazone"].strip().strip('"')
    date = row["date"].strip().strip('"')[:10]
    price_str = row["current_price"].strip().strip('"')
    seazone_prices[iid][date] = int(price_str) if price_str else None
print(f"  Loaded {sum(len(v) for v in seazone_prices.values())} price entries")

# ── Load gapper status (id_seazone → date → {gap,min_stay,gapper,origin}) ─────
print("Loading gapper status...")
gapper_data: dict[str, dict] = defaultdict(dict)
for row in load_csv_files(
    os.path.join(BASE, "gapper_status_raw.csv"),
    os.path.join(BASE, "gapper_status_may_jul.csv"),
):
    iid = row["id_seazone"].strip()
    date = row["date"].strip()[:10]
    gapper_val = int(row["gapper"]) if row.get("gapper") else 0
    existing = gapper_data[iid].get(date)
    if existing is None or gapper_val > existing.get("gapper", 0):
        gapper_data[iid][date] = {
            "gap": int(row["gap"]) if row.get("gap") else None,
            "min_stay": float(row["min_stay"]) if row.get("min_stay") else None,
            "gapper": gapper_val,
            "origin": row.get("origin", "").strip(),
        }
print(f"  Loaded {sum(len(v) for v in gapper_data.values())} gapper entries")

# ── Build upcoming gaps list ──────────────────────────────────────────────────
print("Building gap records...")
gap_groups: dict[str, dict] = {}

for csv_path in [
    os.path.join(BASE, "gapper_status_raw.csv"),
    os.path.join(BASE, "gapper_status_may_jul.csv"),
]:
    if not os.path.exists(csv_path):
        continue
    with open(csv_path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            iid = row["id_seazone"].strip()
            date = row["date"].strip()[:10]
            gap_size = int(row["gap"]) if row.get("gap") else None
            key = f"{iid}|{date}"
            if key not in gap_groups:
                gap_groups[key] = {"id_seazone": iid, "date": date, "gap_size": gap_size}

seen_gaps: set = set()
upcoming_gaps = []

for key, info in sorted(gap_groups.items()):
    iid = info["id_seazone"]
    date = info["date"]
    gap_size = info["gap_size"] or 1

    if gap_size > 2:
        continue

    dedup_key = f"{iid}|{date}|{gap_size}"
    if dedup_key in seen_gaps:
        continue
    seen_gaps.add(dedup_key)

    gs = gapper_data.get(iid, {}).get(date, {})
    sz_price = seazone_prices.get(iid, {}).get(date)
    sz_price_airbnb = round(sz_price * MARKUP_AIRBNB) if sz_price else None

    comp = comp_data.get(iid, {}).get(date, {})
    p50 = comp.get("p50")
    p25 = comp.get("p25")
    p75 = comp.get("p75")
    n_comp = comp.get("n", 0)

    price_vs_market = None
    price_diff_pct = None
    if sz_price_airbnb and p50:
        price_diff_pct = round((sz_price_airbnb - p50) / p50 * 100, 1)
        if sz_price_airbnb > p75:
            price_vs_market = "above_p75"
        elif sz_price_airbnb > p50:
            price_vs_market = "above_p50"
        elif sz_price_airbnb > p25:
            price_vs_market = "at_market"
        else:
            price_vs_market = "below_p25"

    recommendation = build_recommendation(
        gap_size=gap_size,
        gapper_val=gs.get("gapper", 0),
        origin=gs.get("origin", ""),
        min_stay=gs.get("min_stay"),
        sz_price=sz_price,
        sz_price_airbnb=sz_price_airbnb,
        p25=p25,
        p50=p50,
        p75=p75,
        price_vs_market=price_vs_market,
        price_diff_pct=price_diff_pct,
    )

    d = ddate.fromisoformat(date)
    gap_end = (d + timedelta(days=gap_size)).isoformat()
    potential_revenue = (sz_price or 0) * gap_size

    upcoming_gaps.append({
        "id": f"{iid}_{date}",
        "property_code": iid,
        "gap_start": date,
        "gap_end": gap_end,
        "gap_nights": gap_size,
        "seazone_base_price": sz_price,
        "seazone_airbnb_price": sz_price_airbnb,
        "potential_revenue": round(potential_revenue, 2),
        "competitor_p25": p25,
        "competitor_p50": p50,
        "competitor_p75": p75,
        "n_competitors": n_comp,
        "price_vs_market": price_vs_market,
        "price_diff_pct": price_diff_pct,
        "gapper_status": gs.get("gapper", 0),
        "gapper_origin": gs.get("origin", ""),
        "min_stay_applied": gs.get("min_stay"),
        **recommendation,
    })

upcoming_gaps.sort(key=lambda x: (x["gap_start"], x["property_code"]))

print(f"\n=== RESULTS ===")
print(f"Total upcoming gaps: {len(upcoming_gaps)}")
print(f"With competitor prices: {sum(1 for g in upcoming_gaps if g['competitor_p50'])}")
print(f"With Seazone price: {sum(1 for g in upcoming_gaps if g['seazone_base_price'])}")
print(f"Gapper applied: {sum(1 for g in upcoming_gaps if g['gapper_status'] > 0)}")
print(f"Price above P75: {sum(1 for g in upcoming_gaps if g['price_vs_market'] == 'above_p75')}")
print(f"Price above P50: {sum(1 for g in upcoming_gaps if g['price_vs_market'] == 'above_p50')}")

months = {}
for g in upcoming_gaps:
    m = g["gap_start"][:7]
    months[m] = months.get(m, 0) + 1
print("\nBy month:")
for m, c in sorted(months.items()):
    print(f"  {m}: {c} gaps")

total_rev = sum(g["potential_revenue"] for g in upcoming_gaps)
unique_listings = len(set(g["property_code"] for g in upcoming_gaps))
print(f"\nUnique listings: {unique_listings}")
print(f"Total potential revenue: R${total_rev:,.0f}")

# Save
out = os.path.join(DATA_DIR, "upcoming_gaps.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(upcoming_gaps, f, ensure_ascii=False, separators=(",", ":"))

file_size_kb = os.path.getsize(out) // 1024
print(f"\nSaved: {out} ({file_size_kb} KB)")

# Update summary.json
summary_file = os.path.join(DATA_DIR, "summary.json")
with open(summary_file, encoding="utf-8") as f:
    summary = json.load(f)

summary["upcoming_gaps"] = len(upcoming_gaps)
summary["upcoming_listings"] = unique_listings
summary["upcoming_revenue"] = round(total_rev, 2)
summary["upcoming_with_competitor_data"] = sum(1 for g in upcoming_gaps if g["competitor_p50"])
summary["upcoming_period"] = "Abr–Jul 2026"

with open(summary_file, "w", encoding="utf-8") as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)

print("Updated summary.json")
