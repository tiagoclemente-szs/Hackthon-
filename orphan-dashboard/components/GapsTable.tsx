"use client"

import { useState } from "react"
import type { Gap } from "@/lib/types"
import { formatCurrency, formatDate, getUrgencyColor, getUrgencyLabel, getActionColor } from "@/lib/utils"
import { Badge } from "./ui/badge"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "./ui/table"
import { ChevronLeft, ChevronRight } from "lucide-react"

const PAGE_SIZE = 50

interface Props {
  gaps: Gap[]
}

export function GapsTable({ gaps }: Props) {
  const [page, setPage] = useState(0)

  const totalPages = Math.ceil(gaps.length / PAGE_SIZE)
  const start = page * PAGE_SIZE
  const rows = gaps.slice(start, start + PAGE_SIZE)

  return (
    <div className="rounded-lg border border-border bg-card">
      <div className="px-4 py-3 border-b border-border flex items-center justify-between">
        <h2 className="text-sm font-medium text-foreground">
          Gaps Detalhados
        </h2>
        <span className="text-xs text-muted-foreground">
          {gaps.length.toLocaleString("pt-BR")} registros
        </span>
      </div>

      <div className="overflow-x-auto">
        <Table>
          <TableHeader>
            <TableRow className="border-border hover:bg-transparent">
              <TableHead className="text-xs text-muted-foreground w-24">Código</TableHead>
              <TableHead className="text-xs text-muted-foreground w-20">Gap</TableHead>
              <TableHead className="text-xs text-muted-foreground w-20">Noites</TableHead>
              <TableHead className="text-xs text-muted-foreground w-28">Cidade</TableHead>
              <TableHead className="text-xs text-muted-foreground w-28">OTA</TableHead>
              <TableHead className="text-xs text-muted-foreground w-24 text-right">Preço/Noite</TableHead>
              <TableHead className="text-xs text-muted-foreground w-24 text-right">Receita Pot.</TableHead>
              <TableHead className="text-xs text-muted-foreground w-24">Urgência</TableHead>
              <TableHead className="text-xs text-muted-foreground">Ação Sugerida</TableHead>
              <TableHead className="text-xs text-muted-foreground">Categoria</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {rows.map((g) => (
              <TableRow key={g.id} className="border-border hover:bg-muted/30 transition-colors">
                <TableCell className="font-mono text-xs text-foreground py-2.5">{g.property_code}</TableCell>
                <TableCell className="text-xs text-muted-foreground py-2.5 whitespace-nowrap">
                  {formatDate(g.gap_start)}
                  {g.gap_nights === 2 && <span className="text-zinc-500"> → {formatDate(g.gap_end)}</span>}
                </TableCell>
                <TableCell className="py-2.5">
                  <span className="text-xs font-mono text-center px-1.5 py-0.5 rounded bg-muted text-muted-foreground">
                    {g.gap_nights}n
                  </span>
                </TableCell>
                <TableCell className="text-xs text-foreground py-2.5">{g.city}</TableCell>
                <TableCell className="text-xs text-muted-foreground py-2.5">{g.ota}</TableCell>
                <TableCell className="text-xs font-mono text-right py-2.5 text-foreground">
                  {g.night_price > 0 ? formatCurrency(g.night_price) : "—"}
                </TableCell>
                <TableCell className="text-xs font-mono text-right py-2.5 text-emerald-400">
                  {g.potential_revenue > 0 ? formatCurrency(g.potential_revenue) : "—"}
                </TableCell>
                <TableCell className="py-2.5">
                  <Badge variant="outline" className={`text-xs px-1.5 py-0 border ${getUrgencyColor(g.urgency)}`}>
                    {getUrgencyLabel(g.urgency)}
                  </Badge>
                </TableCell>
                <TableCell className={`text-xs py-2.5 ${getActionColor(g.recommended_action)}`}>
                  {g.action_label}
                </TableCell>
                <TableCell className="text-xs text-muted-foreground py-2.5 max-w-48 truncate font-mono">
                  {g.category !== "N/A" ? g.category : "—"}
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </div>

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex items-center justify-between px-4 py-3 border-t border-border">
          <span className="text-xs text-muted-foreground">
            Página {page + 1} de {totalPages} · {start + 1}–{Math.min(start + PAGE_SIZE, gaps.length)} de {gaps.length.toLocaleString("pt-BR")}
          </span>
          <div className="flex items-center gap-1">
            <button
              onClick={() => setPage((p) => Math.max(0, p - 1))}
              disabled={page === 0}
              className="p-1.5 rounded border border-border bg-card hover:bg-accent disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
            >
              <ChevronLeft className="h-4 w-4" />
            </button>
            <button
              onClick={() => setPage((p) => Math.min(totalPages - 1, p + 1))}
              disabled={page === totalPages - 1}
              className="p-1.5 rounded border border-border bg-card hover:bg-accent disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
            >
              <ChevronRight className="h-4 w-4" />
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
