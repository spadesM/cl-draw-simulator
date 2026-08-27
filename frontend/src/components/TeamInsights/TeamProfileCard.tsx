"use client";

import React from "react";
import { TeamInsights } from "@/types";
import { getCountryFlag, POT_COLORS } from "@/lib/countryFlags";
import {
  Trophy,
  Shield,
  Target,
  Flame,
  Sparkles,
  Home,
  Plane,
  Cpu,
} from "lucide-react";

interface TeamProfileCardProps {
  insights: TeamInsights;
}

export function TeamProfileCard({ insights }: TeamProfileCardProps) {
  const { team, schedule_difficulty } = insights;
  const potStyle = POT_COLORS[team.pot] || POT_COLORS[1];

  return (
    <div className="glass-panel rounded-2xl p-5 border border-slate-800 shadow-xl relative overflow-hidden">
      <div className="absolute -top-12 -right-12 w-48 h-48 rounded-full bg-blue-600/10 blur-3xl pointer-events-none" />

      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        {/* Left: Team Info */}
        <div className="flex items-center gap-4">
          <div className="w-16 h-16 rounded-2xl bg-gradient-to-tr from-slate-900 via-slate-800 to-slate-700 flex items-center justify-center text-3xl shadow-inner border border-slate-700/60 shrink-0">
            {getCountryFlag(team.country)}
          </div>
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <h2 className="text-xl font-black text-white tracking-tight">
                {team.name}
              </h2>
              <span
                className={`text-xs font-bold px-2 py-0.5 rounded-lg border ${potStyle.bg} ${potStyle.text} ${potStyle.border}`}
              >
                Pot {team.pot} Seed
              </span>
              <span className="text-xs px-2 py-0.5 rounded-lg bg-slate-800 text-slate-300 border border-slate-700">
                {team.country}
              </span>
            </div>
            <p className="text-xs text-slate-400 mt-1 flex items-center gap-3">
              <span>
                UEFA Coefficient:{" "}
                <strong className="text-slate-200 font-mono">
                  {team.coefficient.toFixed(1)}
                </strong>
              </span>
              <span>•</span>
              <span className="flex items-center gap-1.5 text-cyan-300">
                <Home className="w-3.5 h-3.5 text-emerald-400" /> 4 Home Matches
                <span>•</span>
                <Plane className="w-3.5 h-3.5 text-blue-400" /> 4 Away Matches
              </span>
            </p>
          </div>
        </div>

        {/* Right: Key Analytics Badges */}
        <div className="grid grid-cols-3 gap-2.5 sm:gap-3">
          {/* Average Schedule Difficulty */}
          <div className="bg-slate-900/80 px-3 py-2 rounded-xl border border-slate-800 text-center">
            <div className="text-[10px] uppercase font-bold text-slate-400 flex items-center justify-center gap-1">
              <Target className="w-3 h-3 text-cyan-400" />
              <span>Expected Diff</span>
            </div>
            <div className="text-base font-black text-cyan-300 font-mono mt-0.5">
              {schedule_difficulty.average_coefficient_sum.toFixed(0)} pts
            </div>
            <div className="text-[10px] text-slate-400 font-medium">
              Σ 8 Opponents
            </div>
          </div>

          {/* Hardest Possible Draw */}
          <div className="bg-slate-900/80 px-3 py-2 rounded-xl border border-rose-950/40 text-center">
            <div className="text-[10px] uppercase font-bold text-rose-400 flex items-center justify-center gap-1">
              <Flame className="w-3 h-3 text-rose-500" />
              <span>Hardest Draw</span>
            </div>
            <div className="text-base font-black text-rose-300 font-mono mt-0.5">
              {schedule_difficulty.hardest_draw_coefficient_sum.toFixed(0)} pts
            </div>
            <div className="text-[10px] text-rose-400/80 font-mono font-medium">
              Worst-case set
            </div>
          </div>

          {/* Easiest Possible Draw */}
          <div className="bg-slate-900/80 px-3 py-2 rounded-xl border border-emerald-950/40 text-center">
            <div className="text-[10px] uppercase font-bold text-emerald-400 flex items-center justify-center gap-1">
              <Sparkles className="w-3 h-3 text-emerald-400" />
              <span>Easiest Draw</span>
            </div>
            <div className="text-base font-black text-emerald-300 font-mono mt-0.5">
              {schedule_difficulty.easiest_draw_coefficient_sum.toFixed(0)} pts
            </div>
            <div className="text-[10px] text-emerald-400/80 font-mono font-medium">
              Best-case set
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
