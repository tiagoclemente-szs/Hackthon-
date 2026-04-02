"use client"

import { Card, CardContent, CardHeader, CardTitle } from "../ui/card"
import type { GapByOta } from "@/lib/types"

import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer, Legend } from "recharts"

interface Props {
  data: GapByOta[]
}

const COLORS = ["#3b82f6", "#f97316", "#a855f7", "#10b981", "#ef4444", "#f59e0b", "#06b6d4"]

export function OtaChart({ data }: Props) {
  const top5 = data
    .filter((d) => d.ota && d.ota !== "N/A")
    .slice(0, 6)

  return (
    <Card className="bg-card border-border">
      <CardHeader className="pb-2 pt-4 px-4">
        <CardTitle className="text-sm font-medium text-muted-foreground">
          Distribuição por OTA
        </CardTitle>
      </CardHeader>
      <CardContent className="px-2 pb-4">
        <ResponsiveContainer width="100%" height={200}>
          <PieChart>
            <Pie
              data={top5}
              dataKey="gap_count"
              nameKey="ota"
              cx="50%"
              cy="50%"
              outerRadius={70}
              innerRadius={35}
              paddingAngle={2}
            >
              {top5.map((_, i) => (
                <Cell key={i} fill={COLORS[i % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip
              contentStyle={{ background: "#18181b", border: "1px solid #27272a", borderRadius: "6px" }}
              labelStyle={{ color: "#e4e4e7", fontSize: 12 }}
              formatter={(value, name) => [
                `${Number(value).toLocaleString("pt-BR")} gaps`,
                `${name}`,
              ]}
            />
            <Legend
              iconSize={8}
              iconType="circle"
              formatter={(value) => <span style={{ color: "#a1a1aa", fontSize: 11 }}>{value}</span>}
            />
          </PieChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  )
}
