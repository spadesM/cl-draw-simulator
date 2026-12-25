"use client";

import React from "react";
import { LiveDrawState, LiveFixtureSlot, Team } from "@/types";
import { getCountryFlag, POT_COLORS, getProbabilityColor } from "@/lib/countryFlags";
import {
  Target,
  Shield,
  Home,
  Plane,
  Sparkles,
  TrendingUp,
  X,
  ChevronDown,
  Activity,
  CheckCircle2,
  Clock,
  Layers,
} from "lucide-react";

interface LiveTeamFocusCardProps {
  teams: Team[];
  focusedTeamName: string;
  liveState: LiveDrawState;
  onSelectFocusedTeam: (teamName: string) => void;
  onClearFocus: () => void;
}

export function LiveTeamFocusCard({
  teams,
  focusedTeamName,
  liveState,
  onSelectFocusedTeam,
  onClearFocus,
}: LiveTeamFocusCardProps) {
  const team = teams.find((t) => t.name === focusedTeamName);
  if (!team) return null;

  const potStyle = POT_COLORS[team.pot] || POT_COLORS[1];
  const potFixtures = liveState.team_fixtures[team.name] || {};
  const allDrawnOpps: LiveFixtureSlot[] = Object.values(potFixtures).flat();
  const drawnCount = allDrawnOpps.length;
  const isComplete = drawnCount === 8;

  // Calculate difficulty score so far
  const currentCoeffSum = allDrawnOpps.reduce((acc, opp) => acc + opp.coefficient, 0);

  // Matchup probabilities for unallocated slots
  const teamProbMap = liveState.matchup_matrix[team.name] || {};

  return (
    <div className="glass-panel rounded-3xl p-5 border-2 border-amber-500/40 shadow-2xl bg-gradient-to-br from-slate-900/95 via-slate-900/90 to-amber-950/20 relative overflow-hidden animate-fadeIn">
      {/* Background ambient glow */}
      <div className="absolute -top-24 -right-24 w-72 h-72 bg-amber-500/10 rounded-full blur-3xl pointer-events-none" />

      {/* Header bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-800 pb-4 mb-4">
        <div className="flex items-center gap-3">
          <div className="flex items-center justify-center w-12 h-12 rounded-2xl bg-gradient-to-tr from-amber-500 to-orange-600 shadow-lg shadow-amber-500/30 text-2xl">
            {getCountryFlag(team.country)}
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span className="flex items-center gap-1 text-[11px] font-extrabold uppercase tracking-widest text-amber-400 bg-amber-500/15 px-2 py-0.5 rounded-full border border-amber-500/30">
                <Target className="w-3 h-3 text-amber-300" />
                <span>Live Team Spotlight</span>
              </span>
              <span
                className={`text-[10px] font-bold px-2 py-0.5 rounded-md border ${potStyle.bg} ${potStyle.text} ${potStyle.border}`}
              >
                Pot {team.pot}
              </span>
            </div>
            <h2 className="text-xl font-black text-white tracking-tight flex items-center gap-2 mt-0.5">
              <span>{team.name}</span>
              <span className="text-xs text-slate-400 font-normal">
                ({team.country}) • Coeff {team.coefficient.toFixed(0)}
              </span>
            </h2>
          </div>
        </div>

        {/* Team Selector & Close Button */}
        <div className="flex items-center gap-2">
          <div className="relative">
            <select
              value={focusedTeamName}
              onChange={(e) => onSelectFocusedTeam(e.target.value)}
              className="appearance-none bg-slate-950 text-xs font-bold text-slate-200 border border-slate-700/80 rounded-xl px-3 py-2 pr-8 hover:border-amber-400 focus:outline-none focus:ring-2 focus:ring-amber-400 transition-all cursor-pointer"
            >
              {teams.map((t) => (
                <option key={t.name} value={t.name}>
                  {getCountryFlag(t.country)} {t.name} (P{t.pot})
                </option>
              ))}
            </select>
            <ChevronDown className="w-3.5 h-3.5 text-slate-400 absolute right-2.5 top-3 pointer-events-none" />
          </div>

          <button
            onClick={onClearFocus}
            title="Focus modunu kapat"
            className="p-2 rounded-xl bg-slate-900/80 hover:bg-slate-800 text-slate-400 hover:text-white border border-slate-700 transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Progress & Live Stats Bar */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-3 mb-5">
        {/* Draw Progress */}
        <div className="bg-slate-950/70 p-3 rounded-2xl border border-slate-800 flex flex-col justify-between">
          <div className="flex items-center justify-between text-xs mb-1.5">
            <span className="text-slate-400 font-medium">8 Opponents Assigned:</span>
            <span className="text-amber-300 font-mono font-bold">
              {drawnCount} / 8 Matches
            </span>
          </div>
          <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden">
            <div
              className="h-full bg-gradient-to-r from-amber-500 to-emerald-400 transition-all duration-500 rounded-full"
              style={{ width: `${(drawnCount / 8) * 100}%` }}
            />
          </div>
          <div className="text-[10px] text-slate-500 mt-1 flex items-center justify-between">
            <span>{isComplete ? "✓ All 8 Opponents Fixed" : `${8 - drawnCount} slots remaining`}</span>
            <span>{Math.round((drawnCount / 8) * 100)}%</span>
          </div>
        </div>

        {/* Live Difficulty Score */}
        <div className="bg-slate-950/70 p-3 rounded-2xl border border-slate-800 flex items-center justify-between">
          <div>
            <div className="text-[11px] text-slate-400 font-medium flex items-center gap-1">
              <TrendingUp className="w-3.5 h-3.5 text-cyan-400" />
              <span>Current Schedule Strength:</span>
            </div>
            <div className="text-lg font-mono font-bold text-cyan-300 mt-0.5">
              {currentCoeffSum.toFixed(0)} <span className="text-xs text-slate-500 font-normal">pts</span>
            </div>
          </div>
          <div className="text-[10px] text-right text-slate-500 font-mono">
            <div>Avg expected</div>
            <div className="text-slate-400 font-bold">~540-580 pts</div>
          </div>
        </div>

        {/* Country Protection Status */}
        <div className="bg-slate-950/70 p-3 rounded-2xl border border-slate-800 flex items-center justify-between">
          <div>
            <div className="text-[11px] text-slate-400 font-medium flex items-center gap-1">
              <Shield className="w-3.5 h-3.5 text-emerald-400" />
              <span>Country Protection:</span>
            </div>
            <div className="text-xs font-bold text-emerald-300 mt-1">
              0% vs {team.country} clubs
            </div>
          </div>
          <span className="text-[10px] px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-300 border border-emerald-500/30 font-semibold">
            Active
          </span>
        </div>
      </div>

      {/* 4 Pots Grid for the focused club */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3">
        {[1, 2, 3, 4].map((potNum) => {
          const pStyle = POT_COLORS[potNum] || POT_COLORS[1];
          const oppsInPot = potFixtures[`Pot ${potNum}`] || [];

          // Find ALL potential candidate opponents in this pot
          const potTeams = teams.filter(
            (t) => t.pot === potNum && t.name !== team.name
          );

          const allCandidateOdds = potTeams
            .filter((t) => !oppsInPot.some((drawn) => drawn.name === t.name))
            .map((t) => ({
              ...t,
              prob: teamProbMap[t.name] ?? 0,
            }))
            .sort((a, b) => b.prob - a.prob);

          return (
            <div
              key={potNum}
              className="bg-slate-950/90 rounded-2xl p-3.5 border border-slate-800 flex flex-col justify-between space-y-3"
            >
              {/* Pot Card Header */}
              <div className="flex items-center justify-between border-b border-slate-800/80 pb-2">
                <div className="flex items-center gap-1.5">
                  <span className={`text-xs font-extrabold ${pStyle.text}`}>
                    Pot {potNum} Opponents
                  </span>
                </div>
                <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-slate-900 text-slate-300 border border-slate-800 font-bold">
                  {oppsInPot.length}/2 Drawn
                </span>
              </div>

              {/* Assigned fixtures */}
              <div className="space-y-1.5">
                {oppsInPot.map((opp, idx) => (
                  <div
                    key={idx}
                    className="flex items-center justify-between p-2 rounded-xl bg-slate-900 border border-slate-700/80 text-xs shadow"
                  >
                    <div className="flex items-center gap-2 min-w-0">
                      <span className="text-base shrink-0">{getCountryFlag(opp.country)}</span>
                      <div className="truncate">
                        <div className="font-bold text-white text-xs truncate">
                          {opp.name}
                        </div>
                        <div className="text-[9px] text-slate-400">
                          {opp.country} • Coeff {opp.coefficient.toFixed(0)}
                        </div>
                      </div>
                    </div>

                    <span
                      className={`flex items-center gap-1 text-[9px] font-bold px-1.5 py-0.5 rounded shrink-0 ${
                        opp.location === "Home"
                          ? "bg-emerald-500/20 text-emerald-300 border border-emerald-500/30"
                          : "bg-blue-500/20 text-blue-300 border border-blue-500/30"
                      }`}
                    >
                      {opp.location === "Home" ? <Home className="w-2.5 h-2.5" /> : <Plane className="w-2.5 h-2.5" />}
                      {opp.location}
                    </span>
                  </div>
                ))}
              </div>

              {/* Open slot preview with ALL live candidate odds */}
              {oppsInPot.length < 2 && (
                <div className="p-2.5 rounded-xl bg-slate-900/60 border border-dashed border-slate-800 text-[11px] space-y-2 flex-1 flex flex-col justify-between">
                  <div className="flex items-center justify-between text-[10px] text-amber-300/90 font-semibold border-b border-slate-800/60 pb-1.5">
                    <span className="flex items-center gap-1">
                      <Clock className="w-3 h-3 text-amber-400 animate-pulse" />
                      <span>{2 - oppsInPot.length} Slot Açık</span>
                    </span>
                    <span className="text-[9px] text-slate-400 font-mono font-medium">
                      Tüm Adaylar ({allCandidateOdds.length})
                    </span>
                  </div>

                  {/* Scrollable list of ALL candidates in this pot */}
                  <div className="max-h-[190px] overflow-y-auto space-y-1 pr-1 custom-scrollbar">
                    {allCandidateOdds.map((cand) => {
                      const isZero = cand.prob <= 0.0001;
                      return (
                        <div
                          key={cand.name}
                          className={`flex items-center justify-between p-1.5 rounded-lg text-[10px] border transition-colors ${
                            isZero
                              ? "bg-slate-950/40 border-slate-900 text-slate-600 opacity-60"
                              : "bg-slate-950/80 border-slate-800/80 text-slate-200 hover:border-slate-700"
                          }`}
                        >
                          <div className="truncate max-w-[120px] flex items-center gap-1.5">
                            <span className="text-xs">{getCountryFlag(cand.country)}</span>
                            <span className={`truncate font-medium ${isZero ? "line-through text-slate-600" : "text-white"}`}>
                              {cand.name}
                            </span>
                          </div>

                          <div className="flex items-center gap-1.5 font-mono shrink-0">
                            {isZero ? (
                              <span className="text-[9px] px-1 py-0.2 rounded bg-rose-950/30 text-rose-400 border border-rose-900/30">
                                0.0%
                              </span>
                            ) : (
                              <span className="font-bold text-cyan-300 bg-cyan-950/40 px-1.5 py-0.2 rounded border border-cyan-800/40">
                                {(cand.prob * 100).toFixed(1)}%
                              </span>
                            )}
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
