"use client";

import React from "react";
import {
  Trophy,
  Activity,
  BarChart3,
  Search,
  Radio,
  Cpu,
  Sparkles,
  Layers,
} from "lucide-react";

interface NavbarProps {
  activeTab: "overview" | "insights" | "studio";
  onTabChange: (tab: "overview" | "insights" | "studio") => void;
  wsConnected: boolean;
  totalSimulations: number;
  drawnTeamsCount: number;
}

export function Navbar({
  activeTab,
  onTabChange,
  wsConnected,
  totalSimulations,
  drawnTeamsCount,
}: NavbarProps) {
  return (
    <header className="sticky top-0 z-50 glass-panel border-b border-slate-800/80 px-4 lg:px-8 py-3.5 shadow-2xl backdrop-blur-xl">
      <div className="max-w-7xl mx-auto flex flex-col md:flex-row md:items-center md:justify-between gap-3">
        {/* Brand */}
        <div className="flex items-center gap-3">
          <div className="relative flex items-center justify-center w-10 h-10 rounded-xl bg-gradient-to-tr from-blue-700 via-indigo-600 to-amber-500 shadow-lg shadow-blue-500/25 ring-1 ring-white/20">
            <Trophy className="w-5 h-5 text-amber-300 drop-shadow" />
            <Sparkles className="w-3.5 h-3.5 text-amber-200 absolute -top-1 -right-1 animate-pulse" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="font-extrabold text-lg tracking-tight bg-gradient-to-r from-white via-slate-100 to-blue-300 bg-clip-text text-transparent">
                UCL League Phase Draw Simulator
              </h1>
              <span className="text-[10px] uppercase font-bold tracking-widest px-2 py-0.5 rounded-full bg-blue-500/20 text-blue-300 border border-blue-400/30">
                Official 36-Team Format
              </span>
            </div>
            <p className="text-xs text-slate-400 font-medium flex items-center gap-2">
              <span>Single League Table</span>
              <span>•</span>
              <span>8 Matches / Team (2 per Pot: 1H / 1A)</span>
              <span>•</span>
              <span>144 Total Matches</span>
            </p>
          </div>
        </div>

        {/* Tab Navigation */}
        <nav className="flex items-center bg-slate-900/80 p-1 rounded-xl border border-slate-800/80 shadow-inner">
          <button
            onClick={() => onTabChange("overview")}
            className={`flex items-center gap-2 px-3.5 py-1.5 rounded-lg text-xs font-semibold transition-all duration-200 ${
              activeTab === "overview"
                ? "bg-gradient-to-r from-blue-600 to-indigo-600 text-white shadow-md shadow-blue-500/25 ring-1 ring-white/20"
                : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/50"
            }`}
          >
            <BarChart3 className="w-3.5 h-3.5" />
            <span>36×36 Matrix</span>
          </button>

          <button
            onClick={() => onTabChange("insights")}
            className={`flex items-center gap-2 px-3.5 py-1.5 rounded-lg text-xs font-semibold transition-all duration-200 ${
              activeTab === "insights"
                ? "bg-gradient-to-r from-blue-600 to-indigo-600 text-white shadow-md shadow-blue-500/25 ring-1 ring-white/20"
                : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/50"
            }`}
          >
            <Search className="w-3.5 h-3.5" />
            <span>Team Fixture Odds</span>
          </button>

          <button
            onClick={() => onTabChange("studio")}
            className={`flex items-center gap-2 px-3.5 py-1.5 rounded-lg text-xs font-semibold transition-all duration-200 relative ${
              activeTab === "studio"
                ? "bg-gradient-to-r from-amber-600 to-rose-600 text-white shadow-md shadow-amber-500/25 ring-1 ring-white/20"
                : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/50"
            }`}
          >
            <Radio className="w-3.5 h-3.5 text-amber-400" />
            <span>UEFA Live Draw Studio</span>
            {drawnTeamsCount > 0 && (
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping absolute -top-0.5 -right-0.5" />
            )}
          </button>
        </nav>

        {/* Live Status Indicators */}
        <div className="flex items-center gap-2 text-xs">
          {drawnTeamsCount > 0 && (
            <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-amber-500/15 text-amber-300 border border-amber-500/30 font-semibold">
              <Layers className="w-3.5 h-3.5" />
              <span>{drawnTeamsCount}/36 Drawn</span>
            </div>
          )}

          <div className="hidden sm:flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-slate-800/80 text-slate-300 border border-slate-700/50">
            <Cpu className="w-3.5 h-3.5 text-cyan-400" />
            <span className="font-mono text-[11px] text-cyan-300 font-semibold">
              {totalSimulations.toLocaleString()}
            </span>
            <span className="text-slate-400 text-[11px]">draws</span>
          </div>

          <div
            className={`flex items-center gap-1.5 px-2.5 py-1 rounded-lg border text-[11px] font-medium transition-colors ${
              wsConnected
                ? "bg-emerald-500/10 text-emerald-300 border-emerald-500/30"
                : "bg-rose-500/10 text-rose-300 border-rose-500/30"
            }`}
          >
            <span
              className={`w-2 h-2 rounded-full ${
                wsConnected ? "bg-emerald-400 animate-pulse" : "bg-rose-400"
              }`}
            />
            <span>{wsConnected ? "Live WS" : "Offline"}</span>
          </div>
        </div>
      </div>
    </header>
  );
}
