"use client";

import React from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from "recharts";
import { OpponentOdds } from "@/types";

interface OpponentsOddsChartProps {
  topOpponents: OpponentOdds[];
}

export function OpponentsOddsChart({
  topOpponents,
}: OpponentsOddsChartProps) {
  const chartData = topOpponents.slice(0, 10).map((opp) => ({
    name: opp.name,
    probability: Number((opp.matchup_probability * 100).toFixed(1)),
    pot: opp.pot,
  }));

  return (
    <div className="glass-panel rounded-2xl p-5 border border-slate-800 shadow-xl h-80 flex flex-col justify-between">
      <div className="flex items-center justify-between mb-2">
        <div>
          <h3 className="font-bold text-sm text-white">
            Most Likely Matchups (Odds)
          </h3>
          <p className="text-[11px] text-slate-400">
            Probability of playing against each candidate opponent.
          </p>
        </div>
        <span className="text-xs px-2 py-0.5 rounded bg-blue-500/10 text-blue-300 border border-blue-500/30">
          Top 10 Opponents
        </span>
      </div>

      <div className="flex-1 w-full min-h-[200px]">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart
            data={chartData}
            layout="vertical"
            margin={{ top: 5, right: 30, left: 40, bottom: 5 }}
          >
            <XAxis
              type="number"
              stroke="#64748b"
              fontSize={10}
              unit="%"
              tickLine={false}
              axisLine={{ stroke: "#334155" }}
            />
            <YAxis
              type="category"
              dataKey="name"
              stroke="#cbd5e1"
              fontSize={11}
              tickLine={false}
              axisLine={false}
              width={90}
            />
            <Tooltip
              content={({ active, payload }) => {
                if (active && payload && payload.length) {
                  const data = payload[0].payload;
                  return (
                    <div className="glass-panel p-2.5 rounded-xl border border-slate-700 shadow-xl text-xs">
                      <div className="font-bold text-white mb-0.5">
                        {data.name} (Pot {data.pot})
                      </div>
                      <div className="text-emerald-400 font-mono font-bold">
                        Matchup Odds: {data.probability}%
                      </div>
                    </div>
                  );
                }
                return null;
              }}
            />
            <Bar dataKey="probability" radius={[0, 4, 4, 0]}>
              {chartData.map((entry, index) => {
                const colors = ["#f59e0b", "#06b6d4", "#10b981", "#a855f7"];
                return (
                  <Cell
                    key={`opp-${index}`}
                    fill={colors[entry.pot - 1] || "#3b82f6"}
                  />
                );
              })}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
