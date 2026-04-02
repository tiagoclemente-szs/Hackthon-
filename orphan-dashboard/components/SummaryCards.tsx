"use client"

import { Card, CardContent, CardHeader, CardTitle } from "./ui/card"
import type { Summary } from "@/lib/types"
import { formatCurrency } from "@/lib/utils"
import { TrendingUp, Home, Calendar, Zap } from "lucide-react"

interface Props {
  summary: Summary
  filteredCount: number
}

export function SummaryCards({ summary, filteredCount }: Props) {
  const cards = [
    {
      title: "Gaps Detectados",
      value: summary.total_gaps.toLocaleString("pt-BR"),
      sub: `${summary.one_night_gaps.toLocaleString("pt-BR")} de 1 noite · ${summary.two_night_gaps.toLocaleString("pt-BR")} de 2 noites`,
      icon: Calendar,
      accent: "text-blue-400",
      bg: "bg-blue-400/10",
    },
    {
      title: "Receita Potencial",
      value: formatCurrency(summary.potential_revenue),
      sub: `Média ${formatCurrency(summary.avg_night_price)}/noite`,
      icon: TrendingUp,
      accent: "text-emerald-400",
      bg: "bg-emerald-400/10",
    },
    {
      title: "Imóveis Afetados",
      value: summary.affected_listings.toLocaleString("pt-BR"),
      sub: `de ~2.884 imóveis ativos Seazone`,
      icon: Home,
      accent: "text-violet-400",
      bg: "bg-violet-400/10",
    },
    {
      title: "Filtro Atual",
      value: filteredCount.toLocaleString("pt-BR"),
      sub: `de ${summary.total_gaps.toLocaleString("pt-BR")} gaps totais`,
      icon: Zap,
      accent: "text-amber-400",
      bg: "bg-amber-400/10",
    },
  ]

  return (
    <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
      {cards.map((card) => (
        <Card key={card.title} className="bg-card border-border">
          <CardHeader className="flex flex-row items-center justify-between pb-2 pt-4 px-4">
            <CardTitle className="text-sm font-medium text-muted-foreground">
              {card.title}
            </CardTitle>
            <div className={`p-2 rounded-md ${card.bg}`}>
              <card.icon className={`h-4 w-4 ${card.accent}`} />
            </div>
          </CardHeader>
          <CardContent className="px-4 pb-4">
            <div className={`text-2xl font-bold font-mono ${card.accent}`}>{card.value}</div>
            <p className="text-xs text-muted-foreground mt-1">{card.sub}</p>
          </CardContent>
        </Card>
      ))}
    </div>
  )
}
