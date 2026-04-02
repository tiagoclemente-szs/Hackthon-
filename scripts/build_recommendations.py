"""
build_recommendations.py
Re-calculates recommendations for all gaps in upcoming_gaps.json
using the fully enriched data (min_price, city, category already added).

Must run AFTER:
  1. build_full_upcoming_gaps.py
  2. build_metadata.py
  3. update_min_prices.py

New logic (situations are NOT mutually exclusive — multiple actions per gap):
  1. Estadia mínima bloqueando o gap (hard block ou gap 2n sem gapper 1n)
  2. Pmin ativo acima de P25 → revisar com CS (Proprietário) ou ajustar direto (RM)
  3. Preço acima de P25 dos concorrentes → reduzir preço
  4. Promoções OTA → Early Bird, Última Hora, Genius (max 15%)
  5. Contexto feriado → prioridade máxima

Holiday window: ±1 day around each national holiday date.
"""
import json
import os
from datetime import date, timedelta

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE, "orphan-dashboard", "public", "data")

# ── Feriados nacionais 2026 ───────────────────────────────────────────────────
HOLIDAYS_2026 = [
    ("2026-01-01", "Confraternização Universal"),
    ("2026-02-16", "Carnaval"),
    ("2026-02-17", "Carnaval"),
    ("2026-04-03", "Paixão de Cristo"),
    ("2026-04-21", "Tiradentes"),
    ("2026-05-01", "Dia do Trabalho"),
    ("2026-06-04", "Corpus Christi"),
    ("2026-09-07", "Independência do Brasil"),
    ("2026-10-12", "Nossa Sra Aparecida"),
    ("2026-11-02", "Finados"),
    ("2026-11-15", "Proclamação da República"),
    ("2026-11-20", "Consciência Negra"),
    ("2026-12-25", "Natal"),
]

# Build lookup: date_str → holiday_name (±1 day window)
holiday_lookup: dict[str, str] = {}
for h_str, h_name in HOLIDAYS_2026:
    h_date = date.fromisoformat(h_str)
    for delta in (-1, 0, 1):
        d = (h_date + timedelta(days=delta)).isoformat()
        if d not in holiday_lookup:
            holiday_lookup[d] = h_name  # first/closest holiday wins


def build_recommendation(gap: dict) -> dict:
    gap_size      = gap["gap_nights"]
    gapper_val    = gap.get("gapper_status") or 0
    gapper_origin = gap.get("gapper_origin", "")
    min_stay      = gap.get("min_stay_applied")
    sz_airbnb     = gap.get("seazone_airbnb_price")
    p25           = gap.get("competitor_p25")
    p50           = gap.get("competitor_p50")
    p75           = gap.get("competitor_p75")
    min_price     = gap.get("min_price")
    min_price_origin = gap.get("min_price_origin") or ""
    is_holiday    = gap.get("is_holiday", False)
    holiday_name  = gap.get("holiday_name", "Feriado")

    actions = []

    # ── CONTEXTO: Feriado (priority 0 — aparece primeiro como destaque) ───────
    if is_holiday:
        actions.append({
            "type": "holiday_priority",
            "label": f"Feriado próximo: {holiday_name}",
            "detail": "Data estratégica — alta ocupação na região. Priorizar ação imediata para não perder a janela.",
            "priority": 0,
        })

    # ── BLOQUEADOR 1: Estadia mínima ──────────────────────────────────────────
    # Hard block: min_stay > gap_size (reserva impossível sem ajuste)
    min_stay_hard_block = bool(min_stay and min_stay > gap_size and gapper_val == 0)
    # Soft block: gap=2n, min_stay=2n, sem gapper → ativar 1n dobra as chances
    min_stay_exact_block = bool(
        gap_size == 2 and min_stay and int(min_stay) == 2 and gapper_val == 0
    )

    if min_stay_hard_block:
        actions.append({
            "type": "reduce_min_stay",
            "label": f"Reduzir estadia mínima de {int(min_stay)}n para {gap_size}n",
            "detail": (
                f"Estadia mínima ({int(min_stay)}n) maior que o gap ({gap_size}n) — "
                "reserva impossível sem ajuste. Verificar Sapron."
            ),
            "priority": 1,
        })
    elif min_stay_exact_block:
        actions.append({
            "type": "reduce_min_stay",
            "label": "Ativar Gapper ou reduzir estadia mínima para 1 noite",
            "detail": (
                "Gap de 2 noites com min. estadia de 2n e sem gapper ativo. "
                "Permitir 1n dobra as chances de preencher o gap."
            ),
            "priority": 1,
        })

    # ── BLOQUEADOR 2: Pmin ativo ──────────────────────────────────────────────
    # Nota: origem do pmin não é confiável via Sirius (todos mostram tiago.clemente
    # independente de quem realmente inseriu). Sempre mostrar aviso de verificação.
    if min_price:
        if sz_airbnb and p25 and sz_airbnb > p25:
            actions.append({
                "type": "reduce_pmin_rm",
                "label": f"Ajustar Pmin — verificar origem antes (Sapron)",
                "detail": (
                    f"Pmin R${min_price} + preço Airbnb R${round(sz_airbnb)} "
                    f"acima P25 R${round(p25)}. "
                    "⚠️ verificar se pmin é de proprietário antes de ajustar."
                ),
                "priority": 1,
            })

    # ── AÇÃO DE PREÇO: Comparar vs P25 ───────────────────────────────────────
    ref_price = p25 or p50  # use P25 preferentially; fallback to P50
    if sz_airbnb and ref_price:
        if sz_airbnb > ref_price:
            target = round(ref_price)
            diff_pct = round((sz_airbnb - ref_price) / ref_price * 100)
            ref_label = "P25" if p25 else "P50"
            actions.append({
                "type": "reduce_price",
                "label": f"Reduzir preço para ~R${target}/noite ({ref_label} concorrentes)",
                "detail": (
                    f"Preço Airbnb {diff_pct:+}% acima do {ref_label} dos concorrentes. "
                    "Gaps = reservas de baixíssima antecedência — preço competitivo é essencial."
                ),
                "priority": 2,
            })

    # ── SUGESTÃO OTA: Promoções ───────────────────────────────────────────────
    if ref_price:
        if sz_airbnb and sz_airbnb > ref_price:
            discount_price = round(sz_airbnb * 0.85)
            actions.append({
                "type": "ota_discount",
                "label": "Ativar promoções OTA (até 15% desconto)",
                "detail": (
                    f"Airbnb: Early Bird + Última Hora. Booking: Genius + promoções. "
                    f"Preço com 15% desconto: ~R${discount_price}/n"
                ),
                "priority": 3,
            })
        else:
            actions.append({
                "type": "ota_discount",
                "label": "Ativar promoções de visibilidade OTA",
                "detail": (
                    "Preço competitivo. Early Bird e Última Hora no Airbnb aumentam "
                    "visibilidade mesmo sem desconto agressivo (max 15%)."
                ),
                "priority": 3,
            })

    # ── CONTEXTO: Gapper ativo ────────────────────────────────────────────────
    if gapper_val > 0:
        actions.append({
            "type": "gapper_active",
            "label": f"Gapper ativo — estadia mínima reduzida",
            "detail": (
                f"Sistema aplicou gapper ({gapper_origin}). "
                f"Min. estadia = {int(min_stay) if min_stay else '?'}n. Gap coberto automaticamente."
            ),
            "priority": 4,
        })

    # ── Primary action (ação mais urgente, excluindo contexto) ────────────────
    actionable = [a for a in actions if a["type"] not in ("holiday_priority", "gapper_active")]

    if not actionable:
        if gapper_val > 0:
            primary_action = "monitor"
            action_label = "Aguardar reserva"
            actions.append({
                "type": "monitor",
                "label": "Preço competitivo — aguardar reserva",
                "detail": "Gapper ativo e preço dentro do mercado. Monitorar.",
                "priority": 4,
            })
        else:
            primary_action = "check_system"
            action_label = "Verificar Sapron"
            actions.append({
                "type": "check_system",
                "label": "Verificar configurações no Sapron",
                "detail": "Sem dados de concorrentes. Verificar manualmente.",
                "priority": 4,
            })
    else:
        top = sorted(actionable, key=lambda x: x["priority"])[0]
        primary_action = top["type"]
        label_map = {
            "reduce_min_stay": "Reduzir estadia mínima",
            "review_pmin_cs":  "Revisar Pmin (CS Prop.)",
            "reduce_pmin_rm":  "Reduzir Pmin (RM)",
            "reduce_price":    "Reduzir preço",
            "ota_discount":    "Promoções OTA",
        }
        action_label = label_map.get(primary_action, top["label"][:40])

    return {
        "primary_action": primary_action,
        "action_label": action_label,
        "actions": sorted(actions, key=lambda x: x["priority"]),
    }


# ── Load gaps ─────────────────────────────────────────────────────────────────
print("Loading upcoming_gaps.json...")
gaps_path = os.path.join(DATA_DIR, "upcoming_gaps.json")
with open(gaps_path, encoding="utf-8") as f:
    gaps = json.load(f)
print(f"  {len(gaps)} gaps loaded")

# ── Enrich with holiday flag + recalculate recommendations ───────────────────
print("Recalculating recommendations and holiday flags...")
stats = {
    "holiday": 0,
    "reduce_min_stay": 0,
    "review_pmin_cs": 0,
    "reduce_pmin_rm": 0,
    "reduce_price": 0,
    "ota_discount": 0,
    "monitor": 0,
    "check_system": 0,
}

for gap in gaps:
    # Holiday detection
    gap_start = gap["gap_start"]
    is_holiday = gap_start in holiday_lookup
    holiday_name = holiday_lookup.get(gap_start)
    gap["is_holiday"] = is_holiday
    gap["holiday_name"] = holiday_name
    if is_holiday:
        stats["holiday"] += 1

    # Recalculate recommendation
    rec = build_recommendation(gap)
    gap["primary_action"] = rec["primary_action"]
    gap["action_label"] = rec["action_label"]
    gap["actions"] = rec["actions"]

    pa = rec["primary_action"]
    if pa in stats:
        stats[pa] += 1

# ── Save ──────────────────────────────────────────────────────────────────────
with open(gaps_path, "w", encoding="utf-8") as f:
    json.dump(gaps, f, ensure_ascii=False, separators=(",", ":"))

file_kb = os.path.getsize(gaps_path) // 1024
print(f"\nSaved: {gaps_path} ({file_kb} KB)")
print("\n=== DISTRIBUTION ===")
print(f"  Near holiday:          {stats['holiday']}")
print(f"  reduce_min_stay:       {stats['reduce_min_stay']}")
print(f"  review_pmin_cs:        {stats['review_pmin_cs']}")
print(f"  reduce_pmin_rm:        {stats['reduce_pmin_rm']}")
print(f"  reduce_price:          {stats['reduce_price']}")
print(f"  ota_discount:          {stats['ota_discount']}")
print(f"  monitor:               {stats['monitor']}")
print(f"  check_system:          {stats['check_system']}")
print("Done!")
