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
  CartesianGrid,
} from "recharts";

interface ProbabilityBarChartProps {
  distribution: Record<string, number>;
  mostLikelyGroup: string;
}

export function ProbabilityBarChart({
  distribution,
  mostLikelyGroup,
}: ProbabilityBarChartProps) {
  const chartData = Object.entries(distribution).map(([group, prob]) => ({
    group: `Group ${group}`,
    letter: group,
    probability: Number((prob * 100).toFixed(2)),
    isTop: group === mostLikelyGroup,
  }));

  return (
    <div className="glass-panel rounded-2xl p-5 border border-slate-800 shadow-xl h-80 flex flex-col justify-between">
      <div className="flex items-center justify-between mb-2">
        <div>
          <h3 className="font-bold text-sm text-white">
            Group Assignment Probability (A through I)
          </h3>
          <p className="text-[11px] text-slate-400">
            Percentage chance of landing in each group based on 10,000 simulations.
          </p>
        </div>
        <span className="text-xs font-mono font-bold text-cyan-400 bg-cyan-950/40 px-2 py-0.5 rounded border border-cyan-500/30">
          Target ~11.1%
        </span>
      </div>

      <div className="flex-1 w-full min-h-[200px]">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart
            data={chartData}
            margin={{ top: 10, right: 10, left: -15, bottom: 0 }}
          >
            <CartesianGrid
              strokeDasharray="3 3"
              stroke="#1e293b"
              vertical={false}
            />
            <XAxis
              dataKey="letter"
              stroke="#64748b"
              fontSize={11}
              tickLine={false}
              axisLine={{ stroke: "#334155" }}
            />
            <YAxis
              stroke="#64748b"
              fontSize={11}
              unit="%"
              tickLine={false}
              axisLine={{ stroke: "#334155" }}
              domain={[0, (dataMax: number) => Math.max(15, Math.ceil(dataMax + 2))]}
            />
            <Tooltip
              content={({ active, payload }) => {
                if (active && payload && payload.length) {
                  const data = payload[0].payload;
                  return (
                    <div className="glass-panel p-2.5 rounded-xl border border-slate-700 shadow-xl text-xs">
                      <div className="font-bold text-white mb-0.5">
                        {data.group}
                      </div>
                      <div className="text-cyan-300 font-mono font-bold">
                        Probability: {data.probability}%
                      </div>
                      {data.isTop && (
                        <div className="text-[10px] text-amber-400 mt-1 font-semibold">
                          ★ Most likely placement
                        </div>
                      )}
                    </div>
                  );
                }
                return null;
              }}
            />
            <Bar dataKey="probability" radius={[6, 6, 0, 0]}>
              {chartData.map((entry, index) => (
                <Cell
                  key={`cell-${index}`}
                  fill={
                    entry.isTop
                      ? "#06b6d4" // Bright cyan for top
                      : entry.probability >= 12
                      ? "#3b82f6" // Blue
                      : "#1e3a8a" // Deep blue
                  }
                />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
