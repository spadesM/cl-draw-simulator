"use client";

import React from "react";
import { LiveFixtureSlot, Team } from "@/types";
import { getCountryFlag, POT_COLORS } from "@/lib/countryFlags";
import { Home, Plane, Shield, Sparkles, Target } from "lucide-react";

interface LiveLeagueTableProps {
  teams: Team[];
  teamFixtures: Record<string, Record<string, LiveFixtureSlot[]>>;
  drawnTeams: string[];
  lastDrawnTeam?: string;
  focusedTeamName?: string;
  onSelectTeam: (teamName: string) => void;
  onFocusTeam?: (teamName: string) => void;
}

export function LiveLeagueTable({
  teams,
  teamFixtures,
  drawnTeams,
  lastDrawnTeam,
  focusedTeamName,
  onSelectTeam,
  onFocusTeam,
}: LiveLeagueTableProps) {
  // Find all opponents of focused team
  const focusedOpponents: string[] = focusedTeamName
    ? Object.values(teamFixtures[focusedTeamName] || {})
        .flat()
        .map((o) => o.name)
    : [];

  return (
    <div className="glass-panel rounded-2xl p-5 border border-slate-800 shadow-xl flex flex-col justify-between">
      {/* Header */}
      <div className="flex items-center justify-between border-b border-slate-800 pb-3 mb-4">
        <div>
          <h3 className="font-bold text-sm text-white flex items-center gap-2">
            <span>36-Team League Fixture Schedule Table</span>
          </h3>
          <p className="text-[11px] text-slate-400">
            Each club receives 8 matches (2 per Pot: 1 Home, 1 Away) without same-country opponents.
          </p>
        </div>

        <div className="flex items-center gap-2 text-xs">
          <span className="text-cyan-300 font-mono font-bold">
            {drawnTeams.length}/36 Teams Finalized
          </span>
        </div>
      </div>

      {/* Fixtures List */}
      <div className="overflow-y-auto max-h-[600px] space-y-2 pr-1">
        {teams.map((team) => {
          const isDrawn = drawnTeams.includes(team.name);
          const isJustDrawn = team.name === lastDrawnTeam;
          const isFocused = team.name === focusedTeamName;
          const isOpponentOfFocused = focusedOpponents.includes(team.name);
          const potStyle = POT_COLORS[team.pot] || POT_COLORS[1];
          const potOpps = teamFixtures[team.name] || {};

          return (
            <div
              key={team.name}
              onClick={() => onSelectTeam(team.name)}
              className={`p-3 rounded-2xl border transition-all cursor-pointer ${
                isFocused
                  ? "bg-amber-950/30 border-amber-400 ring-2 ring-amber-400/40 shadow-2xl shadow-amber-500/20"
                  : isJustDrawn
                  ? "bg-slate-900/95 border-cyan-400 ring-2 ring-cyan-400/30 shadow-2xl shadow-cyan-500/20"
                  : isOpponentOfFocused
                  ? "bg-cyan-950/20 border-cyan-500/50 shadow-md shadow-cyan-500/10"
                  : isDrawn
                  ? "bg-slate-900/80 border-slate-800 hover:border-slate-700"
                  : "bg-slate-950/40 border-dashed border-slate-800/80 opacity-70"
              }`}
            >
              <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-2.5">
                {/* Team Info */}
                <div className="flex items-center justify-between min-w-[210px]">
                  <div className="flex items-center gap-2.5">
                    <span className="text-xl">{getCountryFlag(team.country)}</span>
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="font-bold text-xs text-white">
                          {team.name}
                        </span>
                        <span
                          className={`text-[9px] font-bold px-1.5 py-0.2 rounded border ${potStyle.bg} ${potStyle.text} ${potStyle.border}`}
                        >
                          P{team.pot}
                        </span>
                      </div>
                      <div className="text-[10px] text-slate-400">
                        {team.country} • Coeff {team.coefficient.toFixed(0)}
                      </div>
                    </div>
                  </div>

                  {/* Focus Toggle Icon */}
                  {onFocusTeam && (
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        onFocusTeam(team.name);
                      }}
                      title={`Focus on ${team.name}`}
                      className={`p-1.5 rounded-lg text-xs transition-colors ${
                        isFocused
                          ? "bg-amber-500 text-slate-950 font-bold shadow"
                          : "text-slate-500 hover:text-amber-300 hover:bg-slate-800"
                      }`}
                    >
                      <Target className="w-3.5 h-3.5" />
                    </button>
                  )}
                </div>

                {/* 8 Opponents Slots (2 per pot) */}
                <div className="grid grid-cols-4 gap-2 flex-1">
                  {[1, 2, 3, 4].map((p) => {
                    const oppsInPot = potOpps[`Pot ${p}`] || [];
                    const pStyle = POT_COLORS[p] || POT_COLORS[1];

                    return (
                      <div
                        key={p}
                        className="bg-slate-950/60 p-1.5 rounded-xl border border-slate-800/80"
                      >
                        <div className="text-[9px] font-bold text-slate-400 mb-1 flex items-center justify-between">
                          <span className={`${pStyle.text}`}>Pot {p} Opps</span>
                          <span>{oppsInPot.length}/2</span>
                        </div>

                        {oppsInPot.length > 0 ? (
                          <div className="space-y-1">
                            {oppsInPot.map((opp, idx) => (
                              <div
                                key={idx}
                                className="flex items-center justify-between px-1.5 py-0.5 rounded bg-slate-900 text-[10px] border border-slate-800"
                              >
                                <span className="font-semibold text-slate-200 truncate max-w-[70px]">
                                  {opp.name}
                                </span>
                                <span
                                  className={`flex items-center gap-0.5 text-[8px] font-bold px-1 py-0.2 rounded ${
                                    opp.location === "Home"
                                      ? "bg-emerald-500/20 text-emerald-300"
                                      : "bg-blue-500/20 text-blue-300"
                                  }`}
                                >
                                  {opp.location === "Home" ? (
                                    <Home className="w-2 h-2" />
                                  ) : (
                                    <Plane className="w-2 h-2" />
                                  )}
                                  {opp.location}
                                </span>
                              </div>
                            ))}
                          </div>
                        ) : (
                          <div className="text-[9px] text-slate-600 italic py-1 text-center">
                            Waiting draw...
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
