"use client"

import type { Filters } from "@/lib/types"
import { Search, X } from "lucide-react"

interface Props {
  filters: Filters
  onFiltersChange: (f: Filters) => void
  cities: string[]
  otas: string[]
  totalCount: number
  filteredCount: number
}

const selectClass =
  "h-9 px-3 text-sm bg-card border border-border rounded-md text-foreground focus:outline-none focus:ring-1 focus:ring-ring cursor-pointer"

export function DashboardFilters({ filters, onFiltersChange, cities, otas, totalCount, filteredCount }: Props) {
  const set = (key: keyof Filters, value: string) =>
    onFiltersChange({ ...filters, [key]: value })

  const hasFilters = Object.values(filters).some((v) => v !== "")
  const clear = () =>
    onFiltersChange({ city: "", ota: "", urgency: "", gap_nights: "", search: "" })

  return (
    <div className="flex flex-wrap items-center gap-3">
      <div className="relative flex-1 min-w-48">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
        <input
          type="text"
          placeholder="Buscar por código, cidade, categoria..."
          value={filters.search}
          onChange={(e) => set("search", e.target.value)}
          className="w-full h-9 pl-9 pr-3 text-sm bg-card border border-border rounded-md text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-1 focus:ring-ring"
        />
      </div>

      <select
        value={filters.city}
        onChange={(e) => set("city", e.target.value)}
        className={`${selectClass} w-44`}
      >
        <option value="">Todas as cidades</option>
        {cities.map((c) => <option key={c} value={c}>{c}</option>)}
      </select>

      <select
        value={filters.ota}
        onChange={(e) => set("ota", e.target.value)}
        className={`${selectClass} w-40`}
      >
        <option value="">Todas as OTAs</option>
        {otas.map((o) => <option key={o} value={o}>{o}</option>)}
      </select>

      <select
        value={filters.urgency}
        onChange={(e) => set("urgency", e.target.value)}
        className={`${selectClass} w-40`}
      >
        <option value="">Toda urgência</option>
        <option value="urgent">🔴 Urgente (≤3d)</option>
        <option value="high">🟠 Alto (≤7d)</option>
        <option value="medium">🟡 Médio (≤14d)</option>
        <option value="low">🟢 Baixo (&gt;14d)</option>
        <option value="past">⚫ Histórico</option>
      </select>

      <select
        value={filters.gap_nights}
        onChange={(e) => set("gap_nights", e.target.value)}
        className={`${selectClass} w-32`}
      >
        <option value="">1 ou 2 noites</option>
        <option value="1">1 noite</option>
        <option value="2">2 noites</option>
      </select>

      {hasFilters && (
        <button
          onClick={clear}
          className="flex items-center gap-1.5 h-9 px-3 text-sm text-muted-foreground hover:text-foreground border border-border rounded-md bg-card hover:bg-accent transition-colors"
        >
          <X className="h-3.5 w-3.5" />
          Limpar
        </button>
      )}

      <span className="ml-auto text-xs text-muted-foreground">
        {filteredCount.toLocaleString("pt-BR")} de {totalCount.toLocaleString("pt-BR")} gaps
      </span>
    </div>
  )
}
