"use client"

import { useState, useEffect, useMemo } from "react"
import type { Gap, Summary, GapByCity, GapByMonth, GapByOta, Filters, UpcomingGap } from "@/lib/types"
import { filterGaps } from "@/lib/utils"
import { SummaryCards } from "./SummaryCards"
import { DashboardFilters } from "./DashboardFilters"
import { GapsTable } from "./GapsTable"
import { UpcomingGapsTable } from "./UpcomingGapsTable"
import { CityChart } from "./charts/CityChart"
import { MonthChart } from "./charts/MonthChart"
import { OtaChart } from "./charts/OtaChart"
import { Skeleton } from "./ui/skeleton"
import { formatCurrency } from "@/lib/utils"
import { CalendarDays } from "lucide-react"
import Image from "next/image"

type Tab = "upcoming" | "historical"

// Month labels in pt-BR
const MONTH_LABELS: Record<string, string> = {
  "2026-04": "Abr",
  "2026-05": "Mai",
  "2026-06": "Jun",
  "2026-07": "Jul",
  "2025-10": "Out/25",
  "2025-11": "Nov/25",
  "2025-12": "Dez/25",
  "2026-01": "Jan",
  "2026-02": "Fev",
  "2026-03": "Mar",
}

function getMonthLabel(ym: string) {
  return MONTH_LABELS[ym] ?? ym
}

function DateRangeFilter({
  minDate,
  maxDate,
  from,
  to,
  onFromChange,
  onToChange,
}: {
  minDate: string
  maxDate: string
  from: string
  to: string
  onFromChange: (v: string) => void
  onToChange: (v: string) => void
}) {
  const inputCls = "h-8 px-2 text-xs bg-card border border-border rounded-md text-foreground focus:outline-none cursor-pointer"
  return (
    <div className="flex items-center gap-2">
      <CalendarDays className="h-3.5 w-3.5 text-muted-foreground" />
      <input
        type="date"
        value={from}
        min={minDate}
        max={to || maxDate}
        onChange={(e) => onFromChange(e.target.value)}
        className={inputCls}
      />
      <span className="text-xs text-muted-foreground">→</span>
      <input
        type="date"
        value={to}
        min={from || minDate}
        max={maxDate}
        onChange={(e) => onToChange(e.target.value)}
        className={inputCls}
      />
      {(from || to) && (
        <button
          onClick={() => { onFromChange(""); onToChange("") }}
          className="text-xs text-muted-foreground hover:text-foreground px-1.5 py-0.5 rounded border border-border hover:bg-accent transition-colors"
        >
          ✕
        </button>
      )}
    </div>
  )
}

function MonthQuickFilter({
  months,
  selected,
  onSelect,
}: {
  months: { ym: string; count: number }[]
  selected: string
  onSelect: (ym: string) => void
}) {
  return (
    <div className="flex flex-wrap gap-1.5">
      <button
        onClick={() => onSelect("")}
        className={`px-2.5 py-1 text-xs rounded-md border transition-colors ${
          !selected
            ? "bg-indigo-500/20 border-indigo-500/40 text-indigo-300"
            : "bg-card border-border text-muted-foreground hover:text-foreground hover:bg-accent"
        }`}
      >
        Todos
      </button>
      {months.map(({ ym, count }) => (
        <button
          key={ym}
          onClick={() => onSelect(ym === selected ? "" : ym)}
          className={`px-2.5 py-1 text-xs rounded-md border transition-colors ${
            selected === ym
              ? "bg-indigo-500/20 border-indigo-500/40 text-indigo-300"
              : "bg-card border-border text-muted-foreground hover:text-foreground hover:bg-accent"
          }`}
        >
          {getMonthLabel(ym)}
          <span className="ml-1.5 opacity-60">{count}</span>
        </button>
      ))}
    </div>
  )
}

export function Dashboard() {
  const [gaps, setGaps] = useState<Gap[]>([])
  const [upcomingGaps, setUpcomingGaps] = useState<UpcomingGap[]>([])
  const [summary, setSummary] = useState<Summary | null>(null)
  const [byCity, setByCity] = useState<GapByCity[]>([])
  const [byMonth, setByMonth] = useState<GapByMonth[]>([])
  const [byOta, setByOta] = useState<GapByOta[]>([])
  const [loading, setLoading] = useState(true)
  const [tab, setTab] = useState<Tab>("upcoming")

  // Historical filters
  const [filters, setFilters] = useState<Filters>({
    city: "", ota: "", urgency: "", gap_nights: "", search: "",
  })
  const [histDateFrom, setHistDateFrom] = useState("")
  const [histDateTo, setHistDateTo] = useState("")

  // Upcoming date filters
  const [upcomingMonth, setUpcomingMonth] = useState("")
  const [upcomingDateFrom, setUpcomingDateFrom] = useState("")
  const [upcomingDateTo, setUpcomingDateTo] = useState("")

  // Upcoming dimension filters
  const [upcomingCity, setUpcomingCity] = useState("")
  const [upcomingState, setUpcomingState] = useState("")
  const [upcomingCategory, setUpcomingCategory] = useState("")
  const [upcomingGapNights, setUpcomingGapNights] = useState("")
  const [upcomingSearch, setUpcomingSearch] = useState("")
  const [upcomingHolidayOnly, setUpcomingHolidayOnly] = useState(false)

  useEffect(() => {
    Promise.all([
      fetch("/data/gaps.json").then((r) => r.json()),
      fetch("/data/summary.json").then((r) => r.json()),
      fetch("/data/gaps_by_city.json").then((r) => r.json()),
      fetch("/data/gaps_by_month.json").then((r) => r.json()),
      fetch("/data/gaps_by_ota.json").then((r) => r.json()),
      fetch("/data/upcoming_gaps.json").then((r) => r.json()),
    ]).then(([g, s, c, m, o, u]) => {
      setGaps(g)
      setSummary(s)
      setByCity(c)
      setByMonth(m)
      setByOta(o)
      setUpcomingGaps(u)
      setLoading(false)
    })
  }, [])

  // Historical: filter by content + date range
  const filteredGaps = useMemo(() => {
    let result = filterGaps(gaps, filters)
    if (histDateFrom) result = result.filter((g) => g.gap_start >= histDateFrom)
    if (histDateTo) result = result.filter((g) => g.gap_start <= histDateTo)
    return result
  }, [gaps, filters, histDateFrom, histDateTo])

  const cities = useMemo(() => [...new Set(gaps.map((g) => g.city))].sort(), [gaps])
  const otas = useMemo(() => [...new Set(gaps.map((g) => g.ota))].sort(), [gaps])

  // Historical date bounds
  const histMinDate = useMemo(() => gaps.reduce((m, g) => g.gap_start < m ? g.gap_start : m, "9999"), [gaps])
  const histMaxDate = useMemo(() => gaps.reduce((m, g) => g.gap_start > m ? g.gap_start : m, "0000"), [gaps])

  // Upcoming: available months with counts
  const upcomingMonths = useMemo(() => {
    const counts: Record<string, number> = {}
    for (const g of upcomingGaps) {
      const ym = g.gap_start.slice(0, 7)
      counts[ym] = (counts[ym] || 0) + 1
    }
    return Object.entries(counts).sort().map(([ym, count]) => ({ ym, count }))
  }, [upcomingGaps])

  // Upcoming: distinct option lists
  const upcomingCities = useMemo(() => [...new Set(upcomingGaps.map((g) => g.city).filter(Boolean))].sort(), [upcomingGaps])
  const upcomingStates = useMemo(() => [...new Set(upcomingGaps.map((g) => g.state).filter(Boolean))].sort(), [upcomingGaps])
  const upcomingCategories = useMemo(() => [...new Set(upcomingGaps.map((g) => g.category_short).filter(Boolean))].sort(), [upcomingGaps])

  // Upcoming: filter by month quick-select OR custom date range + dimension filters
  const filteredUpcomingGaps = useMemo(() => {
    let result = upcomingGaps
    // Date / month filters
    if (upcomingMonth) {
      result = result.filter((g) => g.gap_start.startsWith(upcomingMonth))
    } else {
      if (upcomingDateFrom) result = result.filter((g) => g.gap_start >= upcomingDateFrom)
      if (upcomingDateTo) result = result.filter((g) => g.gap_start <= upcomingDateTo)
    }
    // Dimension filters
    if (upcomingCity) result = result.filter((g) => g.city === upcomingCity)
    if (upcomingState) result = result.filter((g) => g.state === upcomingState)
    if (upcomingCategory) result = result.filter((g) => g.category_short === upcomingCategory)
    if (upcomingGapNights) result = result.filter((g) => g.gap_nights === Number(upcomingGapNights))
    if (upcomingHolidayOnly) result = result.filter((g) => g.is_holiday)
    if (upcomingSearch) {
      const q = upcomingSearch.toLowerCase()
      result = result.filter((g) => g.property_code.toLowerCase().includes(q))
    }
    return result
  }, [upcomingGaps, upcomingMonth, upcomingDateFrom, upcomingDateTo, upcomingCity, upcomingState, upcomingCategory, upcomingGapNights, upcomingHolidayOnly, upcomingSearch])

  const hasUpcomingFilters = upcomingCity || upcomingState || upcomingCategory || upcomingGapNights || upcomingSearch || upcomingHolidayOnly

  function clearUpcomingFilters() {
    setUpcomingCity(""); setUpcomingState(""); setUpcomingCategory("")
    setUpcomingGapNights(""); setUpcomingSearch(""); setUpcomingHolidayOnly(false)
  }

  // Upcoming summary stats (over filtered data)
  const upcomingStats = useMemo(() => {
    const withData = filteredUpcomingGaps.filter((g) => g.competitor_p50)
    const aboveP75 = filteredUpcomingGaps.filter((g) => g.price_vs_market === "above_p75").length
    const aboveP50 = filteredUpcomingGaps.filter((g) => g.price_vs_market === "above_p50").length
    const gapperActive = filteredUpcomingGaps.filter((g) => g.gapper_status > 0).length
    const totalRev = filteredUpcomingGaps.reduce((a, g) => a + g.potential_revenue, 0)
    return { withData: withData.length, aboveP75, aboveP50, gapperActive, totalRev }
  }, [filteredUpcomingGaps])

  // Upcoming date bounds
  const upcomingMinDate = upcomingMonths[0]?.ym ? `${upcomingMonths[0].ym}-01` : "2026-04-01"
  const upcomingMaxDate = upcomingMonths[upcomingMonths.length - 1]?.ym
    ? `${upcomingMonths[upcomingMonths.length - 1].ym}-31`
    : "2026-07-31"

  const handleUpcomingMonthSelect = (ym: string) => {
    setUpcomingMonth(ym)
    setUpcomingDateFrom("")
    setUpcomingDateTo("")
  }

  const handleUpcomingDateChange = (from: string, to: string) => {
    setUpcomingDateFrom(from)
    setUpcomingDateTo(to)
    if (from || to) setUpcomingMonth("")
  }

  if (loading) return <LoadingSkeleton />

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b border-border bg-card/50 backdrop-blur-sm sticky top-0 z-10">
        <div className="max-w-screen-2xl mx-auto px-6 py-4 flex items-center justify-between">
          <div>
            <h1 className="text-xl font-semibold text-foreground flex items-center gap-2">
              <Image src="/seazone-logo.png" alt="Seazone" width={28} height={28} className="rounded" />
              Seazone Gap Detector
            </h1>
            <p className="text-xs text-muted-foreground mt-0.5">
              Gaps de 1-2 noites entre reservas confirmadas · {summary?.period}
            </p>
          </div>
          <div className="text-right">
            <p className="text-xs text-muted-foreground">Dados via Nekt · Stays · PIC</p>
            <p className="text-xs text-muted-foreground">Atualizado: {summary?.generated_at}</p>
          </div>
        </div>

        {/* Tabs */}
        <div className="max-w-screen-2xl mx-auto px-6">
          <div className="flex gap-1 -mb-px">
            <button
              onClick={() => setTab("upcoming")}
              className={`px-4 py-2 text-sm font-medium border-b-2 transition-colors ${
                tab === "upcoming"
                  ? "border-indigo-500 text-indigo-400"
                  : "border-transparent text-muted-foreground hover:text-foreground"
              }`}
            >
              🎯 Ativas — Abr–Jul 2026
              <span className="ml-2 text-xs bg-indigo-500/20 text-indigo-300 px-1.5 py-0.5 rounded">
                {upcomingGaps.length.toLocaleString("pt-BR")}
              </span>
            </button>
            <button
              onClick={() => setTab("historical")}
              className={`px-4 py-2 text-sm font-medium border-b-2 transition-colors ${
                tab === "historical"
                  ? "border-indigo-500 text-indigo-400"
                  : "border-transparent text-muted-foreground hover:text-foreground"
              }`}
            >
              📊 Histórico
              <span className="ml-2 text-xs bg-zinc-700 text-zinc-300 px-1.5 py-0.5 rounded">
                {gaps.length.toLocaleString("pt-BR")}
              </span>
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-screen-2xl mx-auto px-6 py-6 space-y-6">
        {tab === "upcoming" ? (
          <>
            {/* Month quick filter + date range */}
            <div className="rounded-lg border border-border bg-card p-4 space-y-3">
              <div className="flex items-center justify-between">
                <p className="text-xs font-medium text-foreground">Período</p>
                {filteredUpcomingGaps.length !== upcomingGaps.length && (
                  <span className="text-xs text-muted-foreground">
                    {filteredUpcomingGaps.length.toLocaleString("pt-BR")} de {upcomingGaps.length.toLocaleString("pt-BR")} gaps
                  </span>
                )}
              </div>
              <MonthQuickFilter
                months={upcomingMonths}
                selected={upcomingMonth}
                onSelect={handleUpcomingMonthSelect}
              />
              <div className="flex items-center gap-2 pt-1">
                <span className="text-[10px] text-muted-foreground/70 uppercase tracking-wide">Ou intervalo personalizado:</span>
                <DateRangeFilter
                  minDate={upcomingMinDate}
                  maxDate={upcomingMaxDate}
                  from={upcomingDateFrom}
                  to={upcomingDateTo}
                  onFromChange={(v) => handleUpcomingDateChange(v, upcomingDateTo)}
                  onToChange={(v) => handleUpcomingDateChange(upcomingDateFrom, v)}
                />
              </div>
            </div>

            {/* Dimension filters */}
            <UpcomingFilters
              cities={upcomingCities}
              states={upcomingStates}
              categories={upcomingCategories}
              city={upcomingCity}
              state={upcomingState}
              category={upcomingCategory}
              gapNights={upcomingGapNights}
              search={upcomingSearch}
              holidayOnly={upcomingHolidayOnly}
              hasActive={!!hasUpcomingFilters}
              onCity={(v) => { setUpcomingCity(v); }}
              onState={(v) => { setUpcomingState(v); setUpcomingCity("") }}
              onCategory={setUpcomingCategory}
              onGapNights={setUpcomingGapNights}
              onSearch={setUpcomingSearch}
              onHolidayOnly={() => setUpcomingHolidayOnly((v) => !v)}
              onClear={clearUpcomingFilters}
            />

            {/* Upcoming Summary Cards */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <StatCard
                title="Gaps no Período"
                value={filteredUpcomingGaps.length.toLocaleString("pt-BR")}
                sub={`${upcomingStats.gapperActive} com gapper ativo`}
                color="indigo"
              />
              <StatCard
                title="Receita Potencial"
                value={formatCurrency(upcomingStats.totalRev)}
                sub={`${filteredUpcomingGaps.length} gaps selecionados`}
                color="emerald"
              />
              <StatCard
                title="Preço acima do mercado"
                value={`${upcomingStats.aboveP75 + upcomingStats.aboveP50}`}
                sub={`${upcomingStats.aboveP75} acima P75 · ${upcomingStats.aboveP50} acima P50`}
                color="orange"
              />
              <StatCard
                title="Com dados concorrentes"
                value={`${upcomingStats.withData}`}
                sub={`de ${filteredUpcomingGaps.length} gaps no período`}
                color="blue"
              />
            </div>

            {/* Action breakdown */}
            <ActionBreakdown gaps={filteredUpcomingGaps} />

            {/* Upcoming table */}
            <div className="space-y-3">
              <div>
                <h2 className="text-sm font-semibold text-foreground">Gaps Ativos com Recomendações</h2>
                <p className="text-xs text-muted-foreground mt-0.5">
                  Baseado em: preço atual Stays vs P25/P50/P75 de concorrentes Airbnb · status gapper · markup ×1.19
                </p>
              </div>
              <UpcomingGapsTable gaps={filteredUpcomingGaps} />
            </div>
          </>
        ) : (
          <>
            {/* Historical date range filter */}
            <div className="rounded-lg border border-border bg-card p-4 space-y-2">
              <div className="flex items-center justify-between">
                <p className="text-xs font-medium text-foreground">Período</p>
                {(histDateFrom || histDateTo) && (
                  <span className="text-xs text-muted-foreground">
                    {filteredGaps.length.toLocaleString("pt-BR")} de {gaps.length.toLocaleString("pt-BR")} gaps
                  </span>
                )}
              </div>
              <DateRangeFilter
                minDate={histMinDate !== "9999" ? histMinDate : "2025-10-01"}
                maxDate={histMaxDate !== "0000" ? histMaxDate : "2026-04-30"}
                from={histDateFrom}
                to={histDateTo}
                onFromChange={setHistDateFrom}
                onToChange={setHistDateTo}
              />
            </div>

            {/* Historical Summary Cards */}
            {summary && <SummaryCards summary={summary} filteredCount={filteredGaps.length} />}

            {/* Charts row */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
              <MonthChart data={byMonth} />
              <CityChart data={byCity} />
              <OtaChart data={byOta} />
            </div>

            {/* Filters + Table */}
            <div className="space-y-4">
              <DashboardFilters
                filters={filters}
                onFiltersChange={setFilters}
                cities={cities}
                otas={otas}
                totalCount={gaps.length}
                filteredCount={filteredGaps.length}
              />
              <GapsTable gaps={filteredGaps} />
            </div>
          </>
        )}
      </main>
    </div>
  )
}

function StatCard({ title, value, sub, color }: { title: string; value: string; sub: string; color: string }) {
  const colors: Record<string, string> = {
    indigo: "border-indigo-500/20 bg-indigo-500/5",
    emerald: "border-emerald-500/20 bg-emerald-500/5",
    orange: "border-orange-500/20 bg-orange-500/5",
    blue: "border-blue-500/20 bg-blue-500/5",
  }
  return (
    <div className={`rounded-lg border p-4 ${colors[color] || "border-border bg-card"}`}>
      <p className="text-xs text-muted-foreground">{title}</p>
      <p className="text-2xl font-bold text-foreground mt-1">{value}</p>
      <p className="text-xs text-muted-foreground mt-1">{sub}</p>
    </div>
  )
}

function ActionBreakdown({ gaps }: { gaps: UpcomingGap[] }) {
  const counts = useMemo(() => {
    const c: Record<string, number> = {}
    for (const g of gaps) {
      c[g.primary_action] = (c[g.primary_action] || 0) + 1
    }
    return c
  }, [gaps])

  const total = gaps.length
  if (total === 0) return null

  const items = [
    { key: "reduce_min_stay", label: "Reduzir estadia mínima", desc: "Gap bloqueado por min. estadia — reserva impossível ou sub-otimizada sem ajuste", color: "bg-purple-500", textColor: "text-purple-400" },
    { key: "review_pmin_cs", label: "Revisar Pmin (CS Proprietários)", desc: "Pmin de proprietário ativo — contatar CS antes de ajustar", color: "bg-rose-500", textColor: "text-rose-400" },
    { key: "reduce_pmin_rm", label: "Ajustar Pmin (RM)", desc: "Pmin de RM acima de P25 — reduzir diretamente no Sapron", color: "bg-yellow-500", textColor: "text-yellow-400" },
    { key: "reduce_price", label: "Reduzir preço", desc: "Preço Airbnb acima do P25 dos concorrentes — baixar para competir", color: "bg-red-500", textColor: "text-red-400" },
    { key: "ota_discount", label: "Promoções OTA", desc: "Early Bird + Última Hora (Airbnb) · Genius + promoções (Booking) — máx. 15%", color: "bg-orange-500", textColor: "text-orange-400" },
    { key: "monitor", label: "Aguardar reserva", desc: "Gapper ativo e preço competitivo — sistema ok", color: "bg-green-500", textColor: "text-green-400" },
    { key: "check_system", label: "Sem dados de concorrentes", desc: "Sem P25/P50/P75 disponíveis — verificar manualmente no Sapron", color: "bg-zinc-500", textColor: "text-zinc-400" },
  ].filter((i) => counts[i.key])

  return (
    <div className="rounded-lg border border-border bg-card p-4">
      <h3 className="text-sm font-medium text-foreground mb-3">Distribuição de Ações Recomendadas</h3>
      <div className="space-y-2">
        {items.map((item) => {
          const count = counts[item.key] || 0
          const pct = Math.round((count / total) * 100)
          return (
            <div key={item.key} className="space-y-1">
              <div className="flex items-center justify-between text-xs">
                <span className={`font-medium ${item.textColor}`}>{item.label}</span>
                <span className="text-muted-foreground">{count.toLocaleString("pt-BR")} gaps ({pct}%)</span>
              </div>
              <div className="h-1.5 bg-zinc-800 rounded-full overflow-hidden">
                <div
                  className={`h-full ${item.color} rounded-full transition-all`}
                  style={{ width: `${pct}%` }}
                />
              </div>
              <p className="text-[10px] text-muted-foreground/70">{item.desc}</p>
            </div>
          )
        })}
      </div>
    </div>
  )
}

function UpcomingFilters({
  cities, states, categories,
  city, state, category, gapNights, search, holidayOnly, hasActive,
  onCity, onState, onCategory, onGapNights, onSearch, onHolidayOnly, onClear,
}: {
  cities: string[]; states: string[]; categories: string[]
  city: string; state: string; category: string; gapNights: string; search: string
  holidayOnly: boolean; hasActive: boolean
  onCity: (v: string) => void; onState: (v: string) => void; onCategory: (v: string) => void
  onGapNights: (v: string) => void; onSearch: (v: string) => void
  onHolidayOnly: () => void; onClear: () => void
}) {
  const sel = "h-8 px-2 text-xs bg-card border border-border rounded-md text-foreground focus:outline-none cursor-pointer"
  return (
    <div className="rounded-lg border border-border bg-card p-4 space-y-3">
      {/* Feriados — filtro exclusivo destacado */}
      <div className="flex items-center gap-3">
        <button
          onClick={onHolidayOnly}
          className={`flex items-center gap-1.5 h-8 px-3 text-xs font-medium rounded-md border transition-colors ${
            holidayOnly
              ? "bg-amber-500/20 border-amber-500/40 text-amber-300"
              : "bg-card border-border text-muted-foreground hover:text-foreground hover:bg-accent"
          }`}
        >
          <span>⭐</span>
          Feriados e eventos
          {holidayOnly && <span className="ml-1 opacity-70">ativo</span>}
        </button>
        <span className="text-[10px] text-muted-foreground/60">±1 dia em torno dos feriados nacionais 2026</span>
      </div>
      {/* Demais filtros */}
      <div className="flex items-center gap-2 flex-wrap">
        <select value={state} onChange={(e) => onState(e.target.value)} className={sel}>
          <option value="">Estado</option>
          {states.map((s) => <option key={s} value={s}>{s}</option>)}
        </select>
        <select value={city} onChange={(e) => onCity(e.target.value)} className={sel}>
          <option value="">Cidade</option>
          {cities.map((c) => <option key={c} value={c}>{c}</option>)}
        </select>
        <select value={category} onChange={(e) => onCategory(e.target.value)} className={sel}>
          <option value="">Categoria</option>
          {categories.map((c) => <option key={c} value={c}>{c}</option>)}
        </select>
        <select value={gapNights} onChange={(e) => onGapNights(e.target.value)} className={sel}>
          <option value="">Gap (noites)</option>
          <option value="1">1 noite</option>
          <option value="2">2 noites</option>
        </select>
        <input
          type="text"
          value={search}
          onChange={(e) => onSearch(e.target.value)}
          placeholder="Buscar imóvel..."
          className="h-8 px-2 text-xs bg-card border border-border rounded-md text-foreground placeholder:text-muted-foreground focus:outline-none w-36"
        />
        {hasActive && (
          <button
            onClick={onClear}
            className="h-8 px-2.5 text-xs border border-border rounded-md text-muted-foreground hover:text-foreground hover:bg-accent transition-colors"
          >
            Limpar
          </button>
        )}
      </div>
    </div>
  )
}

function LoadingSkeleton() {
  return (
    <div className="min-h-screen bg-background p-6 space-y-6">
      <div className="flex items-center gap-3 mb-8">
        <Skeleton className="h-8 w-8 rounded" />
        <Skeleton className="h-6 w-48" />
      </div>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {[...Array(4)].map((_, i) => <Skeleton key={i} className="h-28 rounded-lg" />)}
      </div>
      <Skeleton className="h-24 rounded-lg" />
      <Skeleton className="h-96 rounded-lg" />
    </div>
  )
}
