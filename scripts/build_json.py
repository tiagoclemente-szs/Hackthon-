"""build_json.py — Generates static JSON data files from Nekt query results."""
import json, os, datetime
from collections import defaultdict

OUTPUT_DIR = r"C:\Users\Usuario\Desktop\Seazone\projeto\hackthon\orphan-dashboard\public\data"
os.makedirs(OUTPUT_DIR, exist_ok=True)

page_files = [
    r"C:\Users\Usuario\.claude\projects\C--Users-Usuario-Desktop-Seazone-projeto\8694cf85-7de2-42a7-83a0-e60b6f09ed5f\tool-results\mcp-claude_ai_Nekt-execute_sql-1775096053166.txt",
    r"C:\Users\Usuario\.claude\projects\C--Users-Usuario-Desktop-Seazone-projeto\8694cf85-7de2-42a7-83a0-e60b6f09ed5f\tool-results\mcp-claude_ai_Nekt-execute_sql-1775096178480.txt",
    r"C:\Users\Usuario\.claude\projects\C--Users-Usuario-Desktop-Seazone-projeto\8694cf85-7de2-42a7-83a0-e60b6f09ed5f\tool-results\mcp-claude_ai_Nekt-execute_sql-1775096266820.txt",
    r"C:\Users\Usuario\.claude\projects\C--Users-Usuario-Desktop-Seazone-projeto\8694cf85-7de2-42a7-83a0-e60b6f09ed5f\tool-results\mcp-claude_ai_Nekt-execute_sql-1775096388533.txt",
    r"C:\Users\Usuario\.claude\projects\C--Users-Usuario-Desktop-Seazone-projeto\8694cf85-7de2-42a7-83a0-e60b6f09ed5f\tool-results\mcp-claude_ai_Nekt-execute_sql-1775096563257.txt",
]

all_rows = []
for f in page_files:
    with open(f, "r", encoding="utf-8") as fh:
        d = json.load(fh)
    all_rows.extend(d["data"])

COLS = ["listing_id","gap_start","gap_end","gap_nights","night_price","ota",
        "city","listing_type","bedrooms","property_code","category","gap_month","gap_year"]

OTA_MAP = {
    "API airbnb": "Airbnb",
    "API booking.com": "Booking.com",
    "API expedia": "Expedia",
    "API Decolar": "Decolar",
    "External API": "Site Proprio",
}

def clean_ota(ota):
    return OTA_MAP.get(ota, ota or "N/A")

def fix_encoding(s):
    if not s: return s
    try:
        return s.encode("latin-1").decode("utf-8")
    except Exception:
        return s

def recommend_action(gap_nights, days_until_gap):
    if days_until_gap <= 3:
        return "apply_discount_urgent"
    elif days_until_gap <= 7:
        return "apply_discount"
    elif gap_nights == 1:
        return "flexible_min_stay"
    else:
        return "flexible_min_stay"

def action_label(action):
    labels = {
        "apply_discount_urgent": "Desconto urgente (gap em 3 dias)",
        "apply_discount": "Desconto ultima hora (< 7 dias)",
        "flexible_min_stay": "Flexibilizar estadia minima",
    }
    return labels.get(action, action)

def urgency_from_days(days):
    if days < 0: return "past"
    if days <= 3: return "urgent"
    if days <= 7: return "high"
    if days <= 14: return "medium"
    return "low"

today = datetime.date(2026, 4, 1)
gaps = []
for row in all_rows:
    r = dict(zip(COLS, row))
    try:
        gap_start = datetime.date.fromisoformat(r["gap_start"])
        days_until_gap = (gap_start - today).days
    except Exception:
        days_until_gap = 0
    try:
        night_price = float(r["night_price"]) if r["night_price"] else 0
    except Exception:
        night_price = 0
    try:
        gap_nights = int(r["gap_nights"])
    except Exception:
        gap_nights = 1

    action = recommend_action(gap_nights, days_until_gap)
    city = fix_encoding(r.get("city") or "N/A")

    gaps.append({
        "id": f"{r['listing_id']}_{r['gap_start']}",
        "listing_id": r["listing_id"],
        "property_code": r.get("property_code", "N/A"),
        "gap_start": r["gap_start"],
        "gap_end": r["gap_end"],
        "gap_nights": gap_nights,
        "night_price": round(night_price, 2),
        "potential_revenue": round(night_price * gap_nights, 2),
        "ota": clean_ota(r.get("ota", "")),
        "city": city,
        "listing_type": r.get("listing_type", "N/A"),
        "bedrooms": r.get("bedrooms", "N/A"),
        "category": r.get("category", "N/A"),
        "gap_month": int(r.get("gap_month", 1)),
        "gap_year": int(r.get("gap_year", 2025)),
        "days_until_gap": days_until_gap,
        "urgency": urgency_from_days(days_until_gap),
        "recommended_action": action,
        "action_label": action_label(action),
    })

gaps.sort(key=lambda x: x["days_until_gap"])

with open(os.path.join(OUTPUT_DIR, "gaps.json"), "w", encoding="utf-8") as f:
    json.dump(gaps, f, ensure_ascii=False)
print(f"gaps.json: {len(gaps)} records, {os.path.getsize(os.path.join(OUTPUT_DIR, 'gaps.json'))//1024}KB")

summary = {
    "total_gaps": 5137,
    "affected_listings": 1839,
    "potential_revenue": 9154187.23,
    "one_night_gaps": 3125,
    "two_night_gaps": 2012,
    "urgent_gaps": sum(1 for g in gaps if g["urgency"] in ("urgent","high","past")),
    "upcoming_gaps": sum(1 for g in gaps if g["urgency"] in ("medium","low")),
    "avg_night_price": round(sum(g["night_price"] for g in gaps)/len(gaps), 2) if gaps else 0,
    "generated_at": "2026-04-01",
    "period": "Out/2025 - Abr/2026",
}
with open(os.path.join(OUTPUT_DIR, "summary.json"), "w", encoding="utf-8") as f:
    json.dump(summary, f, ensure_ascii=False)
print("summary.json saved:", summary)

gaps_by_city = [
    {"city":"Florianopolis","gap_count":1424,"listings_count":515,"potential_revenue":3459751.87,"avg_night_price":1676.63},
    {"city":"Itapema","gap_count":436,"listings_count":140,"potential_revenue":659014.31,"avg_night_price":1093.59},
    {"city":"Maceio","gap_count":433,"listings_count":148,"potential_revenue":752938.62,"avg_night_price":1239.42},
    {"city":"Penha","gap_count":319,"listings_count":93,"potential_revenue":362700.41,"avg_night_price":848.87},
    {"city":"Balneario Camboriu","gap_count":296,"listings_count":94,"potential_revenue":471751.65,"avg_night_price":1166.61},
    {"city":"Bombinhas","gap_count":263,"listings_count":73,"potential_revenue":478367.06,"avg_night_price":1306.75},
    {"city":"Sao Paulo","gap_count":260,"listings_count":87,"potential_revenue":279527.10,"avg_night_price":779.79},
    {"city":"Salvador","gap_count":230,"listings_count":105,"potential_revenue":270977.85,"avg_night_price":786.07},
    {"city":"Goiania","gap_count":194,"listings_count":76,"potential_revenue":141959.75,"avg_night_price":557.28},
    {"city":"Brasilia","gap_count":167,"listings_count":50,"potential_revenue":184515.89,"avg_night_price":758.46},
    {"city":"Gramado","gap_count":139,"listings_count":33,"potential_revenue":446564.17,"avg_night_price":2232.45},
    {"city":"Porto Alegre","gap_count":128,"listings_count":50,"potential_revenue":95779.37,"avg_night_price":526.69},
    {"city":"Anitapolis","gap_count":123,"listings_count":33,"potential_revenue":80777.69,"avg_night_price":459.68},
    {"city":"Campos do Jordao","gap_count":69,"listings_count":27,"potential_revenue":108174.22,"avg_night_price":1247.19},
    {"city":"Balneario Picarras","gap_count":66,"listings_count":23,"potential_revenue":125377.54,"avg_night_price":1382.70},
    {"city":"Porto Belo","gap_count":63,"listings_count":21,"potential_revenue":133146.60,"avg_night_price":1416.36},
    {"city":"Curitiba","gap_count":57,"listings_count":29,"potential_revenue":44995.70,"avg_night_price":495.87},
    {"city":"Porto Seguro","gap_count":48,"listings_count":28,"potential_revenue":195342.48,"avg_night_price":2961.80},
    {"city":"Blumenau","gap_count":47,"listings_count":21,"potential_revenue":102481.78,"avg_night_price":1497.20},
    {"city":"Imbituba","gap_count":43,"listings_count":15,"potential_revenue":48892.80,"avg_night_price":890.33},
]
with open(os.path.join(OUTPUT_DIR, "gaps_by_city.json"), "w", encoding="utf-8") as f:
    json.dump(gaps_by_city, f, ensure_ascii=False)
print(f"gaps_by_city.json: {len(gaps_by_city)} cities")

monthly = defaultdict(lambda: {"gap_count":0,"potential_revenue":0.0})
month_names = {10:"Out/25",11:"Nov/25",12:"Dez/25",1:"Jan/26",2:"Fev/26",3:"Mar/26",4:"Abr/26"}
for g in gaps:
    key = (g["gap_year"], g["gap_month"])
    monthly[key]["gap_count"] += 1
    monthly[key]["potential_revenue"] += g["potential_revenue"]

gaps_by_month = [{"month":m,"year":y,"label":month_names.get(m,str(m)),"gap_count":v["gap_count"],"potential_revenue":round(v["potential_revenue"],2)}
                 for (y,m),v in sorted(monthly.items())]
with open(os.path.join(OUTPUT_DIR, "gaps_by_month.json"), "w", encoding="utf-8") as f:
    json.dump(gaps_by_month, f, ensure_ascii=False)
print(f"gaps_by_month.json: {len(gaps_by_month)} months")

ota_counts = defaultdict(lambda: {"gap_count":0,"potential_revenue":0.0})
for g in gaps:
    ota_counts[g["ota"]]["gap_count"] += 1
    ota_counts[g["ota"]]["potential_revenue"] += g["potential_revenue"]
gaps_by_ota = sorted([{"ota":k,"gap_count":v["gap_count"],"potential_revenue":round(v["potential_revenue"],2)} for k,v in ota_counts.items()], key=lambda x:-x["gap_count"])
with open(os.path.join(OUTPUT_DIR, "gaps_by_ota.json"), "w", encoding="utf-8") as f:
    json.dump(gaps_by_ota, f, ensure_ascii=False)
print(f"gaps_by_ota.json: {len(gaps_by_ota)} OTAs:", [(x["ota"],x["gap_count"]) for x in gaps_by_ota])

print("\nAll files generated successfully!")
