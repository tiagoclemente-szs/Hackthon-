"""
generate_data.py — Seazone Orphan Nights Dashboard
Queries Nekt MCP (Athena) to detect 1-2 day gaps between confirmed reservations
and generates static JSON files for the Next.js dashboard.

Usage:
    python generate_data.py

Outputs:
    ../orphan-dashboard/public/data/gaps.json
    ../orphan-dashboard/public/data/summary.json
"""

import json
import os
from datetime import datetime, date
from pathlib import Path

# ─────────────────────────────────────────────────────────────────────────────
# NOTE: This script is designed to be run via Claude Code with Nekt MCP access.
# The SQL queries below should be executed via mcp__claude_ai_Nekt__execute_sql
# and results saved to the output paths.
# ─────────────────────────────────────────────────────────────────────────────

OUTPUT_DIR = Path(__file__).parent.parent / "orphan-dashboard" / "public" / "data"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

GAPS_SQL = """
WITH reservations AS (
    SELECT
        _idlisting                                      AS listing_id,
        CAST(checkindate AS DATE)                       AS checkin,
        CAST(checkoutdate AS DATE)                      AS checkout,
        COALESCE(TRY(CAST(price._f_total AS DOUBLE)), 0)    AS total_price,
        COALESCE(TRY(CAST(price._f_nightPrice AS DOUBLE)), 0) AS night_price,
        partner,
        partnercode,
        _id                                             AS reservation_id
    FROM nekt_trusted.stays_reservation_detailsf
    WHERE type = 'booked'
      AND checkindate IS NOT NULL
      AND checkoutdate IS NOT NULL
      AND CAST(checkoutdate AS DATE) >= CURRENT_DATE
      AND CAST(checkindate AS DATE) <= DATE_ADD('day', 180, CURRENT_DATE)
),
with_next AS (
    SELECT
        listing_id,
        checkin,
        checkout,
        night_price,
        total_price,
        partner,
        partnercode,
        reservation_id,
        LEAD(checkin) OVER (PARTITION BY listing_id ORDER BY checkin) AS next_checkin,
        LEAD(reservation_id) OVER (PARTITION BY listing_id ORDER BY checkin) AS next_reservation_id
    FROM reservations
),
gaps AS (
    SELECT
        listing_id,
        checkout                                           AS gap_start,
        next_checkin                                       AS gap_end,
        DATE_DIFF('day', checkout, next_checkin)           AS gap_nights,
        night_price                                        AS prev_night_price,
        partner                                            AS prev_partner,
        partnercode                                        AS prev_partnercode,
        reservation_id                                     AS prev_reservation_id,
        next_reservation_id,
        DATE_DIFF('day', CURRENT_DATE, checkout)           AS days_until_gap
    FROM with_next
    WHERE next_checkin IS NOT NULL
      AND DATE_DIFF('day', checkout, next_checkin) BETWEEN 1 AND 2
      AND CAST(checkout AS DATE) >= CURRENT_DATE
),
enriched AS (
    SELECT
        g.listing_id,
        g.gap_start,
        g.gap_end,
        g.gap_nights,
        g.prev_night_price                                 AS night_price,
        g.prev_partner,
        g.days_until_gap,
        g.prev_reservation_id,
        g.next_reservation_id,
        p.stayslisting_id,
        p.category,
        p.city,
        p.polygon,
        p.listing_type,
        p.strata,
        p.bedrooms
    FROM gaps g
    LEFT JOIN (
        SELECT DISTINCT
            stays_listing_id     AS stayslisting_id,
            category,
            city,
            polygon,
            listing_type,
            strata,
            bedrooms
        FROM nekt_service.sapron_public_property_property
        WHERE stays_listing_id IS NOT NULL
    ) p ON CAST(g.listing_id AS VARCHAR) = CAST(p.stayslisting_id AS VARCHAR)
)
SELECT
    listing_id,
    CAST(gap_start AS VARCHAR)         AS gap_start,
    CAST(gap_end AS VARCHAR)           AS gap_end,
    gap_nights,
    ROUND(night_price, 2)              AS night_price,
    prev_partner                       AS ota,
    days_until_gap,
    prev_reservation_id,
    next_reservation_id,
    COALESCE(category, 'N/A')         AS category,
    COALESCE(city, 'N/A')             AS city,
    COALESCE(polygon, 'N/A')          AS polygon,
    COALESCE(listing_type, 'N/A')     AS listing_type,
    COALESCE(strata, 'N/A')           AS strata,
    COALESCE(CAST(bedrooms AS VARCHAR), 'N/A') AS bedrooms,
    CASE
        WHEN days_until_gap <= 3  THEN 'urgent'
        WHEN days_until_gap <= 7  THEN 'high'
        WHEN days_until_gap <= 14 THEN 'medium'
        ELSE 'low'
    END AS urgency,
    CASE
        WHEN days_until_gap <= 7  THEN 'apply_discount'
        WHEN gap_nights = 1       THEN 'flexible_min_stay'
        ELSE 'flexible_min_stay'
    END AS recommended_action
FROM enriched
ORDER BY days_until_gap ASC, night_price DESC
LIMIT 25000
"""

SUMMARY_SQL = """
WITH reservations AS (
    SELECT
        _idlisting AS listing_id,
        CAST(checkindate AS DATE) AS checkin,
        CAST(checkoutdate AS DATE) AS checkout,
        COALESCE(TRY(CAST(price._f_total AS DOUBLE)), 0) AS total_price,
        COALESCE(TRY(CAST(price._f_nightPrice AS DOUBLE)), 0) AS night_price,
        partner
    FROM nekt_trusted.stays_reservation_detailsf
    WHERE type = 'booked'
      AND checkindate IS NOT NULL
      AND checkoutdate IS NOT NULL
      AND CAST(checkoutdate AS DATE) >= CURRENT_DATE
      AND CAST(checkindate AS DATE) <= DATE_ADD('day', 180, CURRENT_DATE)
),
with_next AS (
    SELECT
        listing_id, checkin, checkout, night_price, total_price, partner,
        LEAD(checkin) OVER (PARTITION BY listing_id ORDER BY checkin) AS next_checkin
    FROM reservations
),
gaps AS (
    SELECT
        listing_id,
        checkout AS gap_start,
        next_checkin AS gap_end,
        DATE_DIFF('day', checkout, next_checkin) AS gap_nights,
        night_price,
        partner,
        DATE_DIFF('day', CURRENT_DATE, checkout) AS days_until_gap
    FROM with_next
    WHERE next_checkin IS NOT NULL
      AND DATE_DIFF('day', checkout, next_checkin) BETWEEN 1 AND 2
      AND CAST(checkout AS DATE) >= CURRENT_DATE
),
enriched AS (
    SELECT
        g.*,
        p.city,
        p.strata
    FROM gaps g
    LEFT JOIN (
        SELECT DISTINCT stays_listing_id AS stayslisting_id, city, strata
        FROM nekt_service.sapron_public_property_property
        WHERE stays_listing_id IS NOT NULL
    ) p ON CAST(g.listing_id AS VARCHAR) = CAST(p.stayslisting_id AS VARCHAR)
)
SELECT
    COUNT(*) AS total_gaps,
    COUNT(DISTINCT listing_id) AS affected_listings,
    SUM(gap_nights * COALESCE(night_price, 0)) AS potential_revenue,
    SUM(CASE WHEN gap_nights = 1 THEN 1 ELSE 0 END) AS one_night_gaps,
    SUM(CASE WHEN gap_nights = 2 THEN 1 ELSE 0 END) AS two_night_gaps,
    SUM(CASE WHEN days_until_gap <= 7 THEN 1 ELSE 0 END) AS urgent_gaps,
    SUM(CASE WHEN days_until_gap BETWEEN 8 AND 30 THEN 1 ELSE 0 END) AS upcoming_gaps,
    ROUND(AVG(night_price), 2) AS avg_night_price
FROM enriched
"""

GAPS_BY_CITY_SQL = """
WITH reservations AS (
    SELECT
        _idlisting AS listing_id,
        CAST(checkindate AS DATE) AS checkin,
        CAST(checkoutdate AS DATE) AS checkout,
        COALESCE(TRY(CAST(price._f_nightPrice AS DOUBLE)), 0) AS night_price,
        partner
    FROM nekt_trusted.stays_reservation_detailsf
    WHERE type = 'booked'
      AND checkindate IS NOT NULL
      AND checkoutdate IS NOT NULL
      AND CAST(checkoutdate AS DATE) >= CURRENT_DATE
      AND CAST(checkindate AS DATE) <= DATE_ADD('day', 180, CURRENT_DATE)
),
with_next AS (
    SELECT
        listing_id, checkout, night_price, partner,
        LEAD(checkin) OVER (PARTITION BY listing_id ORDER BY checkin) AS next_checkin,
        DATE_DIFF('day', CURRENT_DATE, CAST(checkout AS DATE)) AS days_until_gap
    FROM reservations
),
gaps AS (
    SELECT listing_id,
        DATE_DIFF('day', checkout, next_checkin) AS gap_nights,
        night_price, partner, days_until_gap
    FROM with_next
    WHERE next_checkin IS NOT NULL
      AND DATE_DIFF('day', checkout, next_checkin) BETWEEN 1 AND 2
      AND CAST(checkout AS DATE) >= CURRENT_DATE
)
SELECT
    COALESCE(p.city, 'N/A') AS city,
    COUNT(*) AS gap_count,
    COUNT(DISTINCT g.listing_id) AS listings_count,
    ROUND(SUM(g.gap_nights * COALESCE(g.night_price, 0)), 2) AS potential_revenue
FROM gaps g
LEFT JOIN (
    SELECT DISTINCT stays_listing_id AS stayslisting_id, city
    FROM nekt_service.sapron_public_property_property
    WHERE stays_listing_id IS NOT NULL
) p ON CAST(g.listing_id AS VARCHAR) = CAST(p.stayslisting_id AS VARCHAR)
GROUP BY p.city
ORDER BY gap_count DESC
LIMIT 30
"""

GAPS_BY_URGENCY_SQL = """
WITH reservations AS (
    SELECT
        _idlisting AS listing_id,
        CAST(checkindate AS DATE) AS checkin,
        CAST(checkoutdate AS DATE) AS checkout,
        COALESCE(TRY(CAST(price._f_nightPrice AS DOUBLE)), 0) AS night_price
    FROM nekt_trusted.stays_reservation_detailsf
    WHERE type = 'booked'
      AND checkindate IS NOT NULL
      AND checkoutdate IS NOT NULL
      AND CAST(checkoutdate AS DATE) >= CURRENT_DATE
      AND CAST(checkindate AS DATE) <= DATE_ADD('day', 180, CURRENT_DATE)
),
with_next AS (
    SELECT
        listing_id,
        CAST(checkout AS DATE) AS checkout,
        night_price,
        LEAD(CAST(checkin AS DATE)) OVER (PARTITION BY listing_id ORDER BY checkin) AS next_checkin
    FROM reservations
),
gaps AS (
    SELECT
        DATE_DIFF('day', checkout, next_checkin) AS gap_nights,
        night_price,
        DATE_DIFF('day', CURRENT_DATE, checkout) AS days_until_gap
    FROM with_next
    WHERE next_checkin IS NOT NULL
      AND DATE_DIFF('day', checkout, next_checkin) BETWEEN 1 AND 2
      AND checkout >= CURRENT_DATE
)
SELECT
    CASE
        WHEN days_until_gap <= 3  THEN '0-3 dias'
        WHEN days_until_gap <= 7  THEN '4-7 dias'
        WHEN days_until_gap <= 14 THEN '8-14 dias'
        WHEN days_until_gap <= 30 THEN '15-30 dias'
        ELSE '30+ dias'
    END AS urgency_label,
    CASE
        WHEN days_until_gap <= 3  THEN 1
        WHEN days_until_gap <= 7  THEN 2
        WHEN days_until_gap <= 14 THEN 3
        WHEN days_until_gap <= 30 THEN 4
        ELSE 5
    END AS urgency_order,
    COUNT(*) AS gap_count,
    ROUND(SUM(gap_nights * COALESCE(night_price, 0)), 2) AS potential_revenue
FROM gaps
GROUP BY 1, 2
ORDER BY urgency_order
"""


def save_json(data, filename):
    path = OUTPUT_DIR / filename
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, default=str)
    print(f"  Saved {path} ({len(json.dumps(data, default=str)) // 1024}KB)")


def main():
    print("=" * 60)
    print("Seazone — Orphan Nights Data Generator")
    print(f"Generated at: {datetime.now().isoformat()}")
    print("=" * 60)
    print()
    print("SQL queries are stored in this script.")
    print("Run them via Claude Code + Nekt MCP and call save_json() with results.")
    print()
    print("Output directory:", OUTPUT_DIR)
    print()
    print("Queries available:")
    print("  1. GAPS_SQL      → gaps.json (per-gap records)")
    print("  2. SUMMARY_SQL   → summary.json totals")
    print("  3. GAPS_BY_CITY_SQL → gaps_by_city.json")
    print("  4. GAPS_BY_URGENCY_SQL → gaps_by_urgency.json")


if __name__ == "__main__":
    main()
