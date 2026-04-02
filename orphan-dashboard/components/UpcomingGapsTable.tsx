"use client"

import { useState, useMemo } from "react"
import type { UpcomingGap } from "@/lib/types"
import { formatCurrency } from "@/lib/utils"
import { ChevronDown, ChevronRight, TrendingDown, TrendingUp, Minus, AlertTriangle, Clock, CheckCircle } from "lucide-react"

interface Props {
  gaps: UpcomingGap[]
}

const PAGE_SIZE = 50

function PriceMarketBadge({ vs, diff }: { vs: UpcomingGap["price_vs_market"]; diff: number | null }) {
  if (!vs) return <span className="text-muted-foreground text-xs">—</span>
  const configs = {
    above_p75: { label: `+${diff}% acima P75`, icon: TrendingUp, cls: "text-red-400 bg-red-500/10 border-red-500/20" },
    above_p50: { label: `+${diff}% acima P50`, icon: TrendingUp, cls: "text-orange-400 bg-orange-500/10 border-orange-500/20" },
    at_market:  { label: "Na mediana", icon: Minus, cls: "text-green-400 bg-green-500/10 border-green-500/20" },
    below_p25: { label: `${diff}% abaixo P25`, icon: TrendingDown, cls: "text-blue-400 bg-blue-500/10 border-blue-500/20" },
  }
  const cfg = configs[vs]
  const Icon = cfg.icon
  return (
    <span className={`inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[10px] font-medium border ${cfg.cls}`}>
      <Icon className="h-3 w-3" />
      {cfg.label}
    </span>
  )
}

function GapperBadge({ status, origin }: { status: number; origin: string }) {
  if (status === 0) return (
    <span className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[10px] font-medium border text-zinc-400 bg-zinc-500/10 border-zinc-500/20">
      <AlertTriangle className="h-3 w-3" />
      Sem gapper
    </span>
  )
  const isCalendar = origin.includes("Calendário")
  return (
    <span className={`inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[10px] font-medium border ${isCalendar ? "text-emerald-400 bg-emerald-500/10 border-emerald-500/20" : "text-teal-400 bg-teal-500/10 border-teal-500/20"}`}>
      <CheckCircle className="h-3 w-3" />
      Gapper ativo
    </span>
  )
}

function ActionBadge({ action }: { action: string }) {
  const configs: Record<string, { cls: string; label: string }> = {
    reduce_min_stay: { cls: "text-purple-400 bg-purple-500/10 border-purple-500/20", label: "Min. estadia" },
    review_pmin_cs:  { cls: "text-rose-400 bg-rose-500/10 border-rose-500/20",       label: "Pmin CS Prop." },
    reduce_pmin_rm:  { cls: "text-yellow-400 bg-yellow-500/10 border-yellow-500/20", label: "Pmin RM" },
    reduce_price:    { cls: "text-red-400 bg-red-500/10 border-red-500/20",           label: "Reduzir preço" },
    ota_discount:    { cls: "text-orange-400 bg-orange-500/10 border-orange-500/20",  label: "Promoções OTA" },
    monitor:         { cls: "text-green-400 bg-green-500/10 border-green-500/20",     label: "Aguardar" },
    check_system:    { cls: "text-zinc-400 bg-zinc-500/10 border-zinc-500/20",        label: "Sem dados" },
  }
  const cfg = configs[action] ?? { cls: "text-zinc-400 bg-zinc-500/10 border-zinc-500/20", label: "Revisar" }
  return (
    <span className={`inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[10px] font-medium border ${cfg.cls}`}>
      <Clock className="h-3 w-3" />
      {cfg.label}
    </span>
  )
}

function PriceBar({ seazone, p25, p50, p75 }: { seazone: number; p25: number | null; p50: number | null; p75: number | null }) {
  if (!p25 || !p75 || !p50) return null
  const min = Math.min(p25 * 0.8, seazone * 0.85)
  const max = Math.max(p75 * 1.2, seazone * 1.15)
  const range = max - min
  const pct = (v: number) => Math.max(0, Math.min(100, ((v - min) / range) * 100))

  return (
    <div className="mt-3 mb-1">
      <div className="text-[10px] text-muted-foreground mb-1">Posição de preço (base Stays → Airbnb)</div>
      <div className="relative h-3 bg-zinc-800 rounded-full overflow-visible">
        {/* P25-P75 band */}
        <div
          className="absolute h-full bg-green-500/20 rounded-full"
          style={{ left: `${pct(p25)}%`, width: `${pct(p75) - pct(p25)}%` }}
        />
        {/* P50 line */}
        <div
          className="absolute h-full w-0.5 bg-green-400/60"
          style={{ left: `${pct(p50)}%` }}
        />
        {/* Seazone marker */}
        <div
          className="absolute -top-0.5 -translate-x-1/2 h-4 w-1 bg-indigo-400 rounded-sm"
          style={{ left: `${pct(seazone)}%` }}
        />
      </div>
      <div className="flex justify-between mt-1 text-[9px] text-muted-foreground/60">
        <span>P25: {formatCurrency(p25)}</span>
        <span className="text-green-400/80">P50: {formatCurrency(p50)}</span>
        <span>P75: {formatCurrency(p75)}</span>
      </div>
    </div>
  )
}

function ExpandedRow({ gap }: { gap: UpcomingGap }) {
  return (
    <tr>
      <td colSpan={9} className="pb-3 px-4 bg-card/30">
        <div className="border border-border/50 rounded-lg p-4 space-y-4">
          {/* Price comparison */}
          <div className="grid grid-cols-2 md:grid-cols-5 gap-3 text-sm">
            <div>
              <p className="text-[11px] text-muted-foreground mb-0.5">Preço base Stays</p>
              <p className="font-semibold text-foreground">
                {gap.seazone_base_price ? formatCurrency(gap.seazone_base_price) : "—"}<span className="text-xs font-normal text-muted-foreground">/n</span>
              </p>
            </div>
            <div>
              <p className="text-[11px] text-muted-foreground mb-0.5">Preço Airbnb (×1.19)</p>
              <p className="font-semibold text-foreground">
                {gap.seazone_airbnb_price ? formatCurrency(gap.seazone_airbnb_price) : "—"}<span className="text-xs font-normal text-muted-foreground">/n</span>
              </p>
            </div>
            <div>
              <p className="text-[11px] text-muted-foreground mb-0.5">P25 concorrentes</p>
              <p className="font-semibold text-blue-400">
                {gap.competitor_p25 ? formatCurrency(gap.competitor_p25) : "—"}<span className="text-xs font-normal text-muted-foreground">/n</span>
              </p>
            </div>
            <div>
              <p className="text-[11px] text-muted-foreground mb-0.5">P50 concorrentes</p>
              <p className="font-semibold text-green-400">
                {gap.competitor_p50 ? formatCurrency(gap.competitor_p50) : "—"}<span className="text-xs font-normal text-muted-foreground">/n</span>
              </p>
            </div>
            <div>
              <p className="text-[11px] text-muted-foreground mb-0.5">Concorrentes na amostra</p>
              <p className="font-semibold text-foreground">{gap.n_competitors || "—"}</p>
            </div>
          </div>

          {/* Visual price bar */}
          {gap.seazone_airbnb_price && (
            <PriceBar
              seazone={gap.seazone_airbnb_price}
              p25={gap.competitor_p25}
              p50={gap.competitor_p50}
              p75={gap.competitor_p75}
            />
          )}

          {/* Gapper info + Pmin side by side */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-sm">
            <div>
              <p className="text-[11px] text-muted-foreground mb-1">Status da estadia mínima</p>
              <p className="text-foreground">
                {gap.gapper_status > 0
                  ? `✅ Sistema já aplicou gapper (origem: ${gap.gapper_origin}) — min. estadia = ${gap.min_stay_applied?.toFixed(0)}n`
                  : gap.min_stay_applied
                  ? `⚠️ Estadia mínima de ${gap.min_stay_applied?.toFixed(0)}n aplicada (sem gapper)`
                  : "ℹ️ Sem informação de estadia mínima"}
              </p>
            </div>
            <div>
              <p className="text-[11px] text-muted-foreground mb-1">Preço mínimo (Pmin)</p>
              {"min_price" in gap ? (
                gap.min_price ? (
                  <div className="space-y-0.5">
                    <p className="font-semibold text-amber-400">
                      Pmin: R${gap.min_price.toLocaleString("pt-BR")}
                      {gap.min_price_infinite && (
                        <span className="ml-1.5 text-[10px] font-normal text-amber-400/70 bg-amber-500/10 border border-amber-500/20 px-1 py-0.5 rounded">∞ infinito</span>
                      )}
                    </p>
                    <p className="text-[11px] text-orange-400/80 mt-0.5">
                      ⚠️ verificar se pmin é de proprietário antes de ajustar
                    </p>
                  </div>
                ) : (
                  <p className="text-muted-foreground">Pmin: não</p>
                )
              ) : (
                <p className="text-muted-foreground/50 text-xs italic">Dados não carregados — rode update_min_prices.py</p>
              )}
            </div>
          </div>

          {/* Actions */}
          <div>
            <p className="text-[11px] text-muted-foreground mb-2">Ações recomendadas</p>
            <div className="space-y-2">
              {gap.actions.sort((a, b) => a.priority - b.priority).map((act, i) => {
                const isHoliday = act.type === "holiday_priority"
                const isContext = act.type === "gapper_active" || act.type === "monitor"
                const borderCls = isHoliday
                  ? "border-amber-500/30 bg-amber-500/5"
                  : act.priority === 1
                  ? "border-rose-500/20 bg-rose-500/5"
                  : isContext
                  ? "border-border/30 bg-card/20"
                  : "border-border/50 bg-card/30"
                const badgeCls = isHoliday
                  ? "bg-amber-500/20 text-amber-300"
                  : act.priority === 1
                  ? "bg-rose-500/20 text-rose-300"
                  : "bg-zinc-700 text-zinc-400"
                const badgeLabel = isHoliday ? "⭐" : isContext ? "•" : act.priority
                return (
                  <div key={i} className={`flex items-start gap-3 p-2.5 rounded-md border ${borderCls}`}>
                    <span className={`text-xs font-bold px-1.5 py-0.5 rounded mt-0.5 ${badgeCls}`}>{badgeLabel}</span>
                    <div>
                      <p className="text-sm font-medium text-foreground">{act.label}</p>
                      {act.detail && <p className="text-xs text-muted-foreground mt-0.5">{act.detail}</p>}
                    </div>
                  </div>
                )
              })}
            </div>
          </div>
        </div>
      </td>
    </tr>
  )
}

export function UpcomingGapsTable({ gaps }: Props) {
  const [page, setPage] = useState(0)
  const [expanded, setExpanded] = useState<Set<string>>(new Set())
  const [filterAction, setFilterAction] = useState("")

  const filtered = useMemo(() => {
    if (!filterAction) return gaps
    return gaps.filter((g) => g.primary_action === filterAction)
  }, [gaps, filterAction])

  const paged = filtered.slice(page * PAGE_SIZE, (page + 1) * PAGE_SIZE)
  const totalPages = Math.ceil(filtered.length / PAGE_SIZE)

  const toggle = (id: string) => {
    setExpanded((prev) => {
      const next = new Set(prev)
      if (next.has(id)) { next.delete(id) } else { next.add(id) }
      return next
    })
  }

  const actionCounts = useMemo(() => {
    const counts: Record<string, number> = {}
    for (const g of gaps) {
      counts[g.primary_action] = (counts[g.primary_action] || 0) + 1
    }
    return counts
  }, [gaps])

  const selectClass = "h-8 px-2 text-xs bg-card border border-border rounded-md text-foreground focus:outline-none cursor-pointer"

  return (
    <div className="space-y-3">
      {/* Action filter bar */}
      <div className="flex flex-wrap items-center gap-3">
        <select
          value={filterAction}
          onChange={(e) => { setFilterAction(e.target.value); setPage(0) }}
          className={selectClass}
        >
          <option value="">Todas as ações ({gaps.length})</option>
          {actionCounts.reduce_min_stay && <option value="reduce_min_stay">🟣 Min. estadia ({actionCounts.reduce_min_stay})</option>}
          {actionCounts.review_pmin_cs  && <option value="review_pmin_cs">🔴 Pmin CS Prop. ({actionCounts.review_pmin_cs})</option>}
          {actionCounts.reduce_pmin_rm  && <option value="reduce_pmin_rm">🟡 Pmin RM ({actionCounts.reduce_pmin_rm})</option>}
          {actionCounts.reduce_price    && <option value="reduce_price">🔴 Reduzir preço ({actionCounts.reduce_price})</option>}
          {actionCounts.ota_discount    && <option value="ota_discount">🟠 Promoções OTA ({actionCounts.ota_discount})</option>}
          {actionCounts.monitor         && <option value="monitor">🟢 Aguardar ({actionCounts.monitor})</option>}
          {actionCounts.check_system    && <option value="check_system">⚪ Sem dados ({actionCounts.check_system})</option>}
        </select>
        <span className="text-xs text-muted-foreground ml-auto">
          {filtered.length.toLocaleString("pt-BR")} de {gaps.length.toLocaleString("pt-BR")} gaps
        </span>
      </div>

      {/* Table */}
      <div className="rounded-lg border border-border overflow-hidden">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-border bg-card/50">
              <th className="text-left py-2 px-3 w-8" />
              <th className="text-left py-2 px-3 text-xs font-medium text-muted-foreground">Imóvel</th>
              <th className="text-left py-2 px-3 text-xs font-medium text-muted-foreground">Cidade · Categoria</th>
              <th className="text-left py-2 px-3 text-xs font-medium text-muted-foreground">Período do Gap</th>
              <th className="text-left py-2 px-3 text-xs font-medium text-muted-foreground">Noites</th>
              <th className="text-left py-2 px-3 text-xs font-medium text-muted-foreground">Preço Stays</th>
              <th className="text-left py-2 px-3 text-xs font-medium text-muted-foreground">vs Mercado</th>
              <th className="text-left py-2 px-3 text-xs font-medium text-muted-foreground">Gapper</th>
              <th className="text-left py-2 px-3 text-xs font-medium text-muted-foreground">Ação</th>
            </tr>
          </thead>
          <tbody>
            {paged.map((gap) => (
              <>
                <tr
                  key={gap.id}
                  className="border-b border-border/50 hover:bg-card/40 cursor-pointer transition-colors"
                  onClick={() => toggle(gap.id)}
                >
                  <td className="py-2 px-3 text-muted-foreground">
                    {expanded.has(gap.id)
                      ? <ChevronDown className="h-3.5 w-3.5" />
                      : <ChevronRight className="h-3.5 w-3.5" />}
                  </td>
                  <td className="py-2 px-3 text-xs">
                    <span className="font-mono text-foreground">{gap.property_code}</span>
                    {gap.is_holiday && (
                      <span className="ml-1.5 text-[10px] text-amber-400 bg-amber-500/10 border border-amber-500/20 px-1 py-0.5 rounded" title={gap.holiday_name ?? ""}>⭐</span>
                    )}
                  </td>
                  <td className="py-2 px-3 text-xs">
                    <span className="text-foreground">{gap.city || "—"}</span>
                    {gap.category_short && (
                      <span className="ml-1.5 text-[10px] text-muted-foreground/70 bg-zinc-800 px-1 py-0.5 rounded">{gap.category_short}</span>
                    )}
                  </td>
                  <td className="py-2 px-3 text-xs text-muted-foreground">
                    {gap.gap_start} → {gap.gap_end}
                  </td>
                  <td className="py-2 px-3 text-xs">
                    <span className={`px-1.5 py-0.5 rounded font-medium ${
                      gap.gap_nights === 1 ? "bg-indigo-500/20 text-indigo-300" : "bg-purple-500/20 text-purple-300"
                    }`}>
                      {gap.gap_nights}n
                    </span>
                  </td>
                  <td className="py-2 px-3 text-xs text-foreground">
                    {gap.seazone_base_price ? formatCurrency(gap.seazone_base_price) : "—"}
                  </td>
                  <td className="py-2 px-3">
                    <PriceMarketBadge vs={gap.price_vs_market} diff={gap.price_diff_pct} />
                  </td>
                  <td className="py-2 px-3">
                    <GapperBadge status={gap.gapper_status} origin={gap.gapper_origin} />
                  </td>
                  <td className="py-2 px-3">
                    <ActionBadge action={gap.primary_action} />
                  </td>
                </tr>
                {expanded.has(gap.id) && <ExpandedRow key={`${gap.id}-exp`} gap={gap} />}
              </>
            ))}
          </tbody>
        </table>
      </div>

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex items-center justify-between">
          <button
            onClick={() => setPage((p) => Math.max(0, p - 1))}
            disabled={page === 0}
            className="px-3 py-1.5 text-xs border border-border rounded-md bg-card hover:bg-accent disabled:opacity-40 transition-colors"
          >
            Anterior
          </button>
          <span className="text-xs text-muted-foreground">
            Página {page + 1} de {totalPages}
          </span>
          <button
            onClick={() => setPage((p) => Math.min(totalPages - 1, p + 1))}
            disabled={page === totalPages - 1}
            className="px-3 py-1.5 text-xs border border-border rounded-md bg-card hover:bg-accent disabled:opacity-40 transition-colors"
          >
            Próxima
          </button>
        </div>
      )}
    </div>
  )
}
