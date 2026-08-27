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

interface GroupDifficultyRadarProps {
  difficulty: Record<string, number>;
  hardestGroup: string;
  easiestGroup: string;
}

export function GroupDifficultyRadar({
  difficulty,
  hardestGroup,
  easiestGroup,
}: GroupDifficultyRadarProps) {
  const chartData = Object.entries(difficulty).map(([group, score]) => ({
    group: `Group ${group}`,
    letter: group,
    score: Math.round(score),
    isHardest: group === hardestGroup,
    isEasiest: group === easiestGroup,
  }));

  const minScore = Math.min(...Object.values(difficulty));
  const maxScore = Math.max(...Object.values(difficulty));

  return (
    <div className="glass-panel rounded-2xl p-5 border border-slate-800 shadow-xl h-80 flex flex-col justify-between">
      <div className="flex items-center justify-between mb-2">
        <div>
          <h3 className="font-bold text-sm text-white">
            Group Difficulty Rating (Opponent Strength)
          </h3>
          <p className="text-[11px] text-slate-400">
            Average opponent UEFA coefficient sum for each potential group assignment.
          </p>
        </div>
        <div className="flex items-center gap-2 text-[10px]">
          <span className="px-2 py-0.5 rounded bg-rose-500/15 text-rose-300 border border-rose-500/30 font-semibold">
            Hardest: Group {hardestGroup}
          </span>
          <span className="px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-300 border border-emerald-500/30 font-semibold">
            Easiest: Group {easiestGroup}
          </span>
        </div>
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
              domain={[Math.floor(minScore * 0.95), Math.ceil(maxScore * 1.05)]}
              tickLine={false}
              axisLine={{ stroke: "#334155" }}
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
                        Avg Opponent Coeff: {data.score} pts
                      </div>
                      {data.isHardest && (
                        <div className="text-[10px] text-rose-400 mt-1 font-bold">
                          🔥 Hardest Group
                        </div>
                      )}
                      {data.isEasiest && (
                        <div className="text-[10px] text-emerald-400 mt-1 font-bold">
                          ✨ Easiest Group
                        </div>
                      )}
                    </div>
                  );
                }
                return null;
              }}
            />
            <Bar dataKey="score" radius={[6, 6, 0, 0]}>
              {chartData.map((entry, index) => (
                <Cell
                  key={`cell-diff-${index}`}
                  fill={
                    entry.isHardest
                      ? "#f43f5e" // Rose/Red for hardest
                      : entry.isEasiest
                      ? "#10b981" // Emerald for easiest
                      : "#475569" // Slate for intermediate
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
