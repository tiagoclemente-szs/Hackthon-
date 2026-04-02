"""
build_metadata.py
Builds listing_metadata.json with city, state, category for each id_seazone.

Sources:
  - listing_category.csv (GCP competitors.listing_category)
  - sapron_city_state.json (built from Nekt sapron_public_property_property)

City/state priority: Nekt sapron data > parsed from category string
Category: extracted from GCP category string (e.g. "JR-2Q", "SUP-3Q", "MASTER-4Q")
"""
import csv
import json
import os
import re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE, "orphan-dashboard", "public", "data")

# City name normalization (from URL-encoded category format → proper name)
CITY_NORM = {
    "Florianopolis": "Florianópolis",
    "Balneario_Camboriu": "Balneário Camboriú",
    "Balneario_Picarras": "Balneário Piçarras",
    "Bombinhas": "Bombinhas",
    "Porto_Belo": "Porto Belo",
    "Itapema": "Itapema",
    "Itajai": "Itajaí",
    "Gramado": "Gramado",
    "Canela": "Canela",
    "Porto_Alegre": "Porto Alegre",
    "Porto_Seguro": "Porto Seguro",
    "Cabo_Frio": "Cabo Frio",
    "Armacao_dos_Buzios": "Armação dos Búzios",
    "Buzios": "Armação dos Búzios",
    "Ubatuba": "Ubatuba",
    "Campos_do_Jordao": "Campos do Jordão",
    "Petropolis": "Petrópolis",
    "Imbituba": "Imbituba",
    "Camacari": "Camaçari",
    "Trancoso": "Trancoso",
    "Santa_Cruz_Cabralia": "Santa Cruz Cabrália",
    "Ilheus": "Ilhéus",
    "Maceio": "Maceió",
    "Recife": "Recife",
    "Salvador": "Salvador",
    "Goiania": "Goiânia",
    "Brasilia": "Brasília",
    "Sao_Paulo": "São Paulo",
    "Curitiba": "Curitiba",
    "Garopaba": "Garopaba",
    "Marau": "Maraú",
    "Joao_Pessoa": "João Pessoa",
    "Pocos_de_Caldas": "Poços de Caldas",
    "Angra_dos_Reis": "Angra dos Reis",
    "Penha": "Penha",
    "Barra_Velha": "Barra Velha",
    "Urubici": "Urubici",
    "Anita": "Anitápolis",
    "Anitapolis": "Anitápolis",
    "Joinville": "Joinville",
    "Jaguaruna": "Jaguaruna",
    "Bertioga": "Bertioga",
    "Pirenopolis": "Pirenópolis",
    "Caldas_Novas": "Caldas Novas",
    "Mata_de_Sao_Joao": "Mata de São João",
    "Camborio": "Camboriú",
    "Guarapari": "Guarapari",
    "Japaratinga": "Japaratinga",
    "Caucaia": "Caucaia",
    "Marechal_Deodoro": "Marechal Deodoro",
    "Cabedelo": "Cabedelo",
    "Porto_de_Pedras": "Porto de Pedras",
}

# City → State mapping
CITY_STATE = {
    "Florianópolis": "SC", "Balneário Camboriú": "SC", "Balneário Piçarras": "SC",
    "Bombinhas": "SC", "Porto Belo": "SC", "Itapema": "SC", "Itajaí": "SC",
    "Imbituba": "SC", "Garopaba": "SC", "Penha": "SC", "Barra Velha": "SC",
    "Urubici": "SC", "Anitápolis": "SC", "Joinville": "SC", "Jaguaruna": "SC",
    "Camboriú": "SC", "São José": "SC",
    "Gramado": "RS", "Canela": "RS", "Porto Alegre": "RS",
    "Porto Seguro": "BA", "Camaçari": "BA", "Trancoso": "BA",
    "Santa Cruz Cabrália": "BA", "Ilhéus": "BA", "Salvador": "BA",
    "Maraú": "BA", "Mata de São João": "BA", "Japaratinga": "AL",
    "Cabo Frio": "RJ", "Armação dos Búzios": "RJ", "Petrópolis": "RJ",
    "Angra dos Reis": "RJ",
    "Ubatuba": "SP", "Campos do Jordão": "SP", "São Paulo": "SP", "Bertioga": "SP",
    "Curitiba": "PR",
    "Maceió": "AL", "Marechal Deodoro": "AL",
    "João Pessoa": "PB", "Cabedelo": "PB", "Porto de Pedras": "AL",
    "Recife": "PE",
    "Goiânia": "GO", "Pirenópolis": "GO", "Caldas Novas": "GO", "Hidrolândia": "GO",
    "Brasília": "DF", "Taguatinga": "DF", "Águas Claras": "DF",
    "Poços de Caldas": "MG",
    "Guarapari": "ES",
    "Caucaia": "CE",
    "São Joaquim": "SC",
}

def normalize_city(raw: str) -> str:
    """Convert URL-encoded city name to proper name."""
    # Try direct lookup first
    if raw in CITY_NORM:
        return CITY_NORM[raw]
    # Try to replace underscores and match
    cleaned = raw.replace("_", " ")
    return cleaned

def parse_category_string(cat: str) -> dict:
    """
    Parse a category string like:
    "Florianopolis-Canasvieiras_Perto-apartamento-JR-2Q"
    into: {city, neighborhood, property_type, tier, bedrooms, category_short}
    """
    if not cat:
        return {}
    parts = cat.split("-")
    result = {}
    if parts:
        city_raw = parts[0]
        result["city_raw"] = city_raw
        result["city"] = normalize_city(city_raw)
    if len(parts) >= 4:
        tier = parts[-2]  # e.g. "JR", "SUP", "MASTER"
        beds = parts[-1]  # e.g. "2Q", "3Q", "Studio"
        result["tier"] = tier
        result["bedrooms"] = beds
        result["category_short"] = f"{tier}-{beds}"
    elif len(parts) >= 2:
        result["category_short"] = "-".join(parts[1:])
    return result


# ── Load category data from GCP ───────────────────────────────────────────────
print("Loading listing categories...")
category_map: dict[str, dict] = {}
with open(os.path.join(BASE, "listing_category.csv"), newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        iid = row["id_seazone"].strip()
        cat = row.get("category", "").strip()
        if iid:
            parsed = parse_category_string(cat)
            category_map[iid] = {
                "category": cat,
                "category_short": parsed.get("category_short", ""),
                "city_from_category": parsed.get("city", ""),
                "tier": parsed.get("tier", ""),
            }

print(f"  {len(category_map)} category entries loaded")

# ── Load city/state from Nekt sapron data ─────────────────────────────────────
# This file is built from nekt_trusted.sapron_public_property_property
sapron_file = os.path.join(BASE, "sapron_city_state.json")
sapron_map: dict[str, dict] = {}
if os.path.exists(sapron_file):
    with open(sapron_file, encoding="utf-8") as f:
        for entry in json.load(f):
            iid = entry.get("id_seazone", "").strip()
            if iid:
                sapron_map[iid] = {
                    "city": entry.get("city", "").strip(),
                    "state": entry.get("state", "").strip(),
                }
    print(f"  {len(sapron_map)} sapron city/state entries loaded")
else:
    print("  sapron_city_state.json not found — using category data for city")

# ── Build combined metadata ────────────────────────────────────────────────────
print("Building metadata...")

# Load upcoming_gaps to get all listing IDs
with open(os.path.join(DATA_DIR, "upcoming_gaps.json"), encoding="utf-8") as f:
    upcoming_gaps = json.load(f)

listing_ids = set(g["property_code"] for g in upcoming_gaps)
print(f"  {len(listing_ids)} unique listings in upcoming_gaps")

metadata: dict[str, dict] = {}
for iid in listing_ids:
    cat_info = category_map.get(iid, {})
    sapron_info = sapron_map.get(iid, {})

    # City: prefer Nekt sapron (has accents), fallback to category-derived
    city = sapron_info.get("city") or cat_info.get("city_from_category") or ""
    state = sapron_info.get("state") or CITY_STATE.get(city, "")

    metadata[iid] = {
        "city": city,
        "state": state,
        "category": cat_info.get("category", ""),
        "category_short": cat_info.get("category_short", ""),
        "tier": cat_info.get("tier", ""),
    }

# Stats
with_city = sum(1 for v in metadata.values() if v["city"])
with_category = sum(1 for v in metadata.values() if v["category_short"])
print(f"  {with_city}/{len(metadata)} listings with city")
print(f"  {with_category}/{len(metadata)} listings with category")

# Save metadata file
out = os.path.join(DATA_DIR, "listing_metadata.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(metadata, f, ensure_ascii=False, indent=2)
print(f"\nSaved: {out}")

# ── Update upcoming_gaps.json with city/state/category ───────────────────────
print("Updating upcoming_gaps.json with metadata...")
for gap in upcoming_gaps:
    iid = gap["property_code"]
    meta = metadata.get(iid, {})
    gap["city"] = meta.get("city", "")
    gap["state"] = meta.get("state", "")
    gap["category"] = meta.get("category", "")
    gap["category_short"] = meta.get("category_short", "")

out_gaps = os.path.join(DATA_DIR, "upcoming_gaps.json")
with open(out_gaps, "w", encoding="utf-8") as f:
    json.dump(upcoming_gaps, f, ensure_ascii=False, separators=(",", ":"))

print(f"Saved: {out_gaps} ({os.path.getsize(out_gaps) // 1024} KB)")
print("Done!")
