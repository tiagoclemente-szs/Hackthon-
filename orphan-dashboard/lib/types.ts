export interface Gap {
  id: string
  listing_id: string
  property_code: string
  gap_start: string
  gap_end: string
  gap_nights: number
  night_price: number
  potential_revenue: number
  ota: string
  city: string
  listing_type: string
  bedrooms: string
  category: string
  gap_month: number
  gap_year: number
  days_until_gap: number
  urgency: 'urgent' | 'high' | 'medium' | 'low' | 'past'
  recommended_action: string
  action_label: string
}

export interface Summary {
  total_gaps: number
  affected_listings: number
  potential_revenue: number
  one_night_gaps: number
  two_night_gaps: number
  urgent_gaps: number
  upcoming_gaps: number
  avg_night_price: number
  generated_at: string
  period: string
}

export interface GapByCity {
  city: string
  gap_count: number
  listings_count: number
  potential_revenue: number
  avg_night_price: number
}

export interface GapByMonth {
  month: number
  year: number
  label: string
  gap_count: number
  potential_revenue: number
}

export interface GapByOta {
  ota: string
  gap_count: number
  potential_revenue: number
}

export interface Filters {
  city: string
  ota: string
  urgency: string
  gap_nights: string
  search: string
}

export interface RecommendationAction {
  type: string
  label: string
  detail: string
  priority: number
}

export interface UpcomingGap {
  id: string
  property_code: string
  gap_start: string
  gap_end: string
  gap_nights: number
  seazone_base_price: number | null
  seazone_airbnb_price: number | null
  potential_revenue: number
  competitor_p25: number | null
  competitor_p50: number | null
  competitor_p75: number | null
  n_competitors: number
  price_vs_market: 'above_p75' | 'above_p50' | 'at_market' | 'below_p25' | null
  price_diff_pct: number | null
  gapper_status: number
  gapper_origin: string
  min_stay_applied: number | null
  primary_action: string
  action_label: string
  actions: RecommendationAction[]
  city: string
  state: string
  category: string
  category_short: string
  min_price: number | null
  min_price_origin: string | null
  min_price_inserter: string | null
  min_price_infinite: boolean
  is_holiday: boolean
  holiday_name: string | null
}
