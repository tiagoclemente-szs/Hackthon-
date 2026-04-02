"use client"

import { Card, CardContent, CardHeader, CardTitle } from "../ui/card"
import type { GapByCity } from "@/lib/types"
import { formatCurrency } from "@/lib/utils"
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer
} from "recharts"

interface Props {
  data: GapByCity[]
}

export function CityChart({ data }: Props) {
  const top10 = data.slice(0, 10)

  return (
    <Card className="bg-card border-border">
      <CardHeader className="pb-2 pt-4 px-4">
        <CardTitle className="text-sm font-medium text-muted-foreground">
          Top Cidades (gaps)
        </CardTitle>
      </CardHeader>
      <CardContent className="px-2 pb-4">
        <ResponsiveContainer width="100%" height={200}>
          <BarChart
            data={top10}
            layout="vertical"
            margin={{ top: 0, right: 8, left: 50, bottom: 0 }}
          >
            <CartesianGrid strokeDasharray="3 3" stroke="#27272a" horizontal={false} />
            <XAxis
              type="number"
              tick={{ fontSize: 10, fill: "#71717a" }}
              axisLine={false}
              tickLine={false}
            />
            <YAxis
              type="category"
              dataKey="city"
              tick={{ fontSize: 10, fill: "#a1a1aa" }}
              axisLine={false}
              tickLine={false}
              width={55}
            />
            <Tooltip
              contentStyle={{ background: "#18181b", border: "1px solid #27272a", borderRadius: "6px" }}
              labelStyle={{ color: "#e4e4e7", fontSize: 12 }}
              formatter={(value, name) => {
                const v = Number(value)
                if (name === "gap_count") return [v.toLocaleString("pt-BR"), "Gaps"]
                if (name === "potential_revenue") return [formatCurrency(v), "Receita pot."]
                return [`${v}`, `${name}`]
              }}
            />
            <Bar dataKey="gap_count" fill="#6366f1" radius={[0, 3, 3, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  )
}
