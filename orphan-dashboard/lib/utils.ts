import { clsx, type ClassValue } from "clsx"
import { twMerge } from "tailwind-merge"
import type { Gap, Filters } from "./types"

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function formatCurrency(value: number): string {
  return new Intl.NumberFormat("pt-BR", {
    style: "currency",
    currency: "BRL",
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(value)
}

export function formatDate(dateStr: string): string {
  const [year, month, day] = dateStr.split("-")
  return `${day}/${month}/${year}`
}

export function getUrgencyColor(urgency: string): string {
  switch (urgency) {
    case "urgent": return "text-red-400 bg-red-400/10 border-red-400/20"
    case "high": return "text-orange-400 bg-orange-400/10 border-orange-400/20"
    case "medium": return "text-yellow-400 bg-yellow-400/10 border-yellow-400/20"
    case "low": return "text-green-400 bg-green-400/10 border-green-400/20"
    case "past": return "text-zinc-400 bg-zinc-400/10 border-zinc-400/20"
    default: return "text-zinc-400 bg-zinc-400/10 border-zinc-400/20"
  }
}

export function getUrgencyLabel(urgency: string): string {
  switch (urgency) {
    case "urgent": return "Urgente (≤3d)"
    case "high": return "Alto (≤7d)"
    case "medium": return "Médio (≤14d)"
    case "low": return "Baixo (>14d)"
    case "past": return "Histórico"
    default: return urgency
  }
}

export function getActionColor(action: string): string {
  switch (action) {
    case "apply_discount_urgent": return "text-red-300"
    case "apply_discount": return "text-orange-300"
    case "flexible_min_stay": return "text-blue-300"
    default: return "text-zinc-300"
  }
}

export function filterGaps(gaps: Gap[], filters: Filters): Gap[] {
  return gaps.filter((g) => {
    if (filters.city && g.city !== filters.city) return false
    if (filters.ota && g.ota !== filters.ota) return false
    if (filters.urgency && g.urgency !== filters.urgency) return false
    if (filters.gap_nights && g.gap_nights !== parseInt(filters.gap_nights)) return false
    if (filters.search) {
      const q = filters.search.toLowerCase()
      if (
        !g.property_code.toLowerCase().includes(q) &&
        !g.city.toLowerCase().includes(q) &&
        !g.category.toLowerCase().includes(q) &&
        !g.listing_id.toLowerCase().includes(q)
      ) return false
    }
    return true
  })
}
