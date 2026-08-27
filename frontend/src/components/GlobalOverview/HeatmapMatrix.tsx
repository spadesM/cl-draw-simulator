"use client";

import React, { useState, useMemo } from "react";
import { Team } from "@/types";
import { getCountryFlag, getProbabilityColor, POT_COLORS } from "@/lib/countryFlags";
import { Search, Sparkles, ArrowRight, ShieldAlert } from "lucide-react";

interface HeatmapMatrixProps {
  teams: Team[];
  matchupMatrix: Record<string, Record<string, number>>;
  homeMatrix?: Record<string, Record<string, number>>;
  awayMatrix?: Record<string, Record<string, number>>;
  onSelectTeam: (teamName: string) => void;
}

export function HeatmapMatrix({
  teams,
  matchupMatrix,
  homeMatrix,
  awayMatrix,
  onSelectTeam,
}: HeatmapMatrixProps) {
  const [teamPotFilter, setTeamPotFilter] = useState<number | "all">("all");
  const [oppPotFilter, setOppPotFilter] = useState<number | "all">("all");
  const [searchQuery, setSearchQuery] = useState("");
  const [hoveredCell, setHoveredCell] = useState<{
    team1: string;
    team2: string;
    prob: number;
    homeProb: number;
    awayProb: number;
  } | null>(null);

  const filteredTeams = useMemo(() => {
    return teams.filter((t) => {
      const matchesPot = teamPotFilter === "all" || t.pot === teamPotFilter;
      const matchesSearch =
        t.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
        t.country.toLowerCase().includes(searchQuery.toLowerCase());
      return matchesPot && matchesSearch;
    });
  }, [teams, teamPotFilter, searchQuery]);

  const filteredOpponents = useMemo(() => {
    return teams.filter((t) => {
      return oppPotFilter === "all" || t.pot === oppPotFilter;
    });
  }, [teams, oppPotFilter]);

  return (
    <div className="glass-panel rounded-2xl p-5 border border-slate-800 shadow-xl">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-5">
        <div>
          <div className="flex items-center gap-2">
            <h2 className="text-base font-bold text-white tracking-tight flex items-center gap-2">
              <Sparkles className="w-4 h-4 text-amber-400" />
              <span>36 × 36 Opponent Matchup Probability Matrix</span>
            </h2>
            <span className="text-xs px-2 py-0.5 rounded bg-blue-500/10 text-blue-300 border border-blue-500/30">
              Monte Carlo Matchup Odds
            </span>
          </div>
          <p className="text-xs text-slate-400 mt-0.5">
            Probability of each pair playing in the 8-match League Phase (Target: ~22.2% baseline per pot).
          </p>
        </div>

        {/* Filters */}
        <div className="flex flex-wrap items-center gap-2.5">
          {/* Search bar */}
          <div className="relative">
            <Search className="w-3.5 h-3.5 text-slate-400 absolute left-2.5 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              placeholder="Search team or country..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="bg-slate-900/90 text-slate-200 text-xs pl-8 pr-3 py-1.5 rounded-lg border border-slate-700/70 focus:outline-none focus:border-blue-500 w-44 transition-all"
            />
          </div>

          {/* Team Pot Filter */}
          <div className="flex items-center bg-slate-900/80 p-0.5 rounded-lg border border-slate-800 text-xs">
            <span className="text-[10px] text-slate-400 px-2 font-semibold">Row:</span>
            <button
              onClick={() => setTeamPotFilter("all")}
              className={`px-2 py-0.5 text-xs font-semibold rounded ${
                teamPotFilter === "all" ? "bg-blue-600 text-white" : "text-slate-400"
              }`}
            >
              All
            </button>
            {[1, 2, 3, 4].map((p) => (
              <button
                key={p}
                onClick={() => setTeamPotFilter(p)}
                className={`px-2 py-0.5 text-xs font-semibold rounded ${
                  teamPotFilter === p ? "bg-blue-600 text-white" : "text-slate-400"
                }`}
              >
                P{p}
              </button>
            ))}
          </div>

          {/* Opponent Pot Filter */}
          <div className="flex items-center bg-slate-900/80 p-0.5 rounded-lg border border-slate-800 text-xs">
            <span className="text-[10px] text-slate-400 px-2 font-semibold">Col:</span>
            <button
              onClick={() => setOppPotFilter("all")}
              className={`px-2 py-0.5 text-xs font-semibold rounded ${
                oppPotFilter === "all" ? "bg-cyan-600 text-white" : "text-slate-400"
              }`}
            >
              All
            </button>
            {[1, 2, 3, 4].map((p) => (
              <button
                key={p}
                onClick={() => setOppPotFilter(p)}
                className={`px-2 py-0.5 text-xs font-semibold rounded ${
                  oppPotFilter === p ? "bg-cyan-600 text-white" : "text-slate-400"
                }`}
              >
                P{p}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Legend & Hover Display */}
      <div className="flex flex-wrap items-center justify-between gap-3 text-xs bg-slate-900/50 px-4 py-2.5 rounded-xl border border-slate-800/80 mb-4">
        <div className="flex items-center gap-4 text-slate-400">
          <span className="font-semibold text-slate-300">Legend:</span>
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded bg-rose-950/40 border border-rose-500/40 inline-block" />
            <span>0% (Country Protection)</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded bg-blue-500/20 border border-blue-500/30 inline-block" />
            <span>~22.2% (Baseline 2/9)</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded bg-cyan-500/30 border border-cyan-500/40 inline-block" />
            <span>28%+ (High Probability)</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded bg-emerald-500/40 border border-emerald-500/60 inline-block" />
            <span>100% (Fixed Match)</span>
          </div>
        </div>

        {hoveredCell && (
          <div className="flex items-center gap-3 text-cyan-300 font-medium animate-fadeIn">
            <span>
              <strong>{hoveredCell.team1}</strong> vs <strong>{hoveredCell.team2}</strong>
            </span>
            <span className="text-white font-mono font-bold bg-cyan-950/60 px-2 py-0.5 rounded border border-cyan-500/40">
              Total: {(hoveredCell.prob * 100).toFixed(1)}%
            </span>
            <span className="text-xs text-slate-400 font-mono">
              (H: {(hoveredCell.homeProb * 100).toFixed(1)}% | A: {(hoveredCell.awayProb * 100).toFixed(1)}%)
            </span>
          </div>
        )}
      </div>

      {/* 36x36 Matrix Table */}
      <div className="overflow-x-auto rounded-xl border border-slate-800 max-h-[550px] relative">
        <table className="w-full text-left border-collapse text-xs">
          <thead>
            <tr className="bg-slate-900 text-slate-300 border-b border-slate-800 sticky top-0 z-30 shadow-md">
              <th className="py-2.5 px-3 font-bold sticky left-0 z-40 bg-slate-900 w-44">
                Team
              </th>
              <th className="py-2.5 px-1 font-bold text-center w-10">Pot</th>
              {filteredOpponents.map((opp) => (
                <th
                  key={opp.name}
                  className="py-2 px-1 font-bold text-center w-14 text-slate-300 border-l border-slate-800/80 bg-slate-900/95"
                  title={`${opp.name} (${opp.country}, Pot ${opp.pot})`}
                >
                  <div className="text-[10px] truncate max-w-[56px] mx-auto">
                    {opp.name.split(" ")[0]}
                  </div>
                  <div className="text-[8px] text-slate-500 font-mono">P{opp.pot}</div>
                </th>
              ))}
              <th className="py-2.5 px-2 font-bold text-center w-14">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60">
            {filteredTeams.map((team) => {
              const potStyle = POT_COLORS[team.pot] || POT_COLORS[1];
              const teamMatchups = matchupMatrix[team.name] || {};
              const teamHomes = homeMatrix ? homeMatrix[team.name] || {} : {};
              const teamAways = awayMatrix ? awayMatrix[team.name] || {} : {};

              return (
                <tr
                  key={team.name}
                  onClick={() => onSelectTeam(team.name)}
                  className="hover:bg-slate-800/40 transition-colors group cursor-pointer"
                >
                  {/* Team Label */}
                  <td className="py-2 px-3 font-semibold text-white sticky left-0 z-20 bg-slate-950/95 group-hover:bg-slate-900 transition-colors border-r border-slate-800">
                    <div className="flex items-center gap-2">
                      <span className="text-sm">{getCountryFlag(team.country)}</span>
                      <div className="truncate">
                        <div className="font-bold text-slate-100 group-hover:text-blue-300 transition-colors truncate">
                          {team.name}
                        </div>
                        <div className="text-[9px] text-slate-400">
                          {team.country}
                        </div>
                      </div>
                    </div>
                  </td>

                  {/* Pot Badge */}
                  <td className="py-2 px-1 text-center">
                    <span
                      className={`inline-block px-1.5 py-0.2 text-[9px] font-bold rounded border ${potStyle.bg} ${potStyle.text} ${potStyle.border}`}
                    >
                      P{team.pot}
                    </span>
                  </td>

                  {/* Opponent Probability Cells */}
                  {filteredOpponents.map((opp) => {
                    const isSelf = opp.name === team.name;
                    const prob = isSelf ? 0 : teamMatchups[opp.name] ?? 0;
                    const hProb = isSelf ? 0 : teamHomes[opp.name] ?? 0;
                    const aProb = isSelf ? 0 : teamAways[opp.name] ?? 0;

                    let cellStyle = "bg-slate-950/50 text-slate-700";
                    if (isSelf) {
                      cellStyle = "bg-slate-950 text-slate-800 font-bold";
                    } else if (prob >= 0.99) {
                      cellStyle = "bg-emerald-500/30 text-emerald-300 font-bold";
                    } else if (prob >= 0.28) {
                      cellStyle = "bg-cyan-500/25 text-cyan-300 font-semibold";
                    } else if (prob >= 0.18) {
                      cellStyle = "bg-blue-500/20 text-blue-300";
                    } else if (prob > 0) {
                      cellStyle = "bg-slate-800/40 text-slate-400";
                    } else {
                      cellStyle = "bg-rose-950/20 text-rose-500/40";
                    }

                    return (
                      <td
                        key={opp.name}
                        onMouseEnter={() =>
                          !isSelf &&
                          setHoveredCell({
                            team1: team.name,
                            team2: opp.name,
                            prob,
                            homeProb: hProb,
                            awayProb: aProb,
                          })
                        }
                        onMouseLeave={() => setHoveredCell(null)}
                        className={`py-1.5 px-1 text-center font-mono text-[10px] border-l border-slate-800/50 transition-all ${cellStyle}`}
                      >
                        {isSelf ? "•" : prob > 0 ? `${(prob * 100).toFixed(0)}%` : "0%"}
                      </td>
                    );
                  })}

                  <td className="py-2 px-2 text-center">
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        onSelectTeam(team.name);
                      }}
                      className="inline-flex items-center gap-1 text-[9px] font-bold text-blue-400 hover:text-blue-200 px-1.5 py-0.5 rounded bg-blue-500/10 border border-blue-500/30 transition-all"
                    >
                      <span>Odds</span>
                      <ArrowRight className="w-2.5 h-2.5" />
                    </button>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
