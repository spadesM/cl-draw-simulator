"use client";

import React from "react";
import { LiveGroup, Team } from "@/types";
import { getCountryFlag, POT_COLORS } from "@/lib/countryFlags";
import { Shield, Sparkles, AlertTriangle } from "lucide-react";

interface LiveGroupsGridProps {
  groups: LiveGroup[];
  lastDrawnTeam?: string;
  lastDrawnGroup?: number;
  onSelectTeam?: (teamName: string) => void;
}

export function LiveGroupsGrid({
  groups,
  lastDrawnTeam,
  lastDrawnGroup,
  onSelectTeam,
}: LiveGroupsGridProps) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      {groups.map((group) => {
        const isJustDrawn = lastDrawnGroup === group.group_index;
        const totalCoeff = group.teams.reduce((acc, t) => acc + t.coefficient, 0);

        return (
          <div
            key={group.group_letter}
            className={`glass-panel rounded-2xl p-4 border transition-all duration-500 relative flex flex-col justify-between ${
              isJustDrawn
                ? "border-cyan-400 ring-2 ring-cyan-400/30 bg-slate-900/90 shadow-2xl shadow-cyan-500/20"
                : "border-slate-800 hover:border-slate-700"
            }`}
          >
            {/* Group Header */}
            <div>
              <div className="flex items-center justify-between border-b border-slate-800 pb-2.5 mb-3">
                <div className="flex items-center gap-2.5">
                  <span className="flex items-center justify-center w-7 h-7 rounded-xl bg-gradient-to-tr from-blue-600 to-indigo-600 font-extrabold text-white text-xs shadow-md shadow-blue-500/30">
                    {group.group_letter}
                  </span>
                  <h3 className="font-bold text-sm text-white">
                    Group {group.group_letter}
                  </h3>
                </div>

                <div className="flex items-center gap-2 text-xs">
                  <span className="text-[11px] font-mono text-slate-400 font-semibold">
                    {group.teams.length}/4
                  </span>
                  {totalCoeff > 0 && (
                    <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-900 text-cyan-300 border border-slate-800">
                      Σ {totalCoeff.toFixed(0)} pts
                    </span>
                  )}
                </div>
              </div>

              {/* 4 Pot Slots (P1 to P4) */}
              <div className="space-y-2">
                {[1, 2, 3, 4].map((potNum) => {
                  const teamInPot = group.teams.find((t) => t.pot === potNum);
                  const potStyle = POT_COLORS[potNum] || POT_COLORS[1];
                  const isThisTeamJustDrawn =
                    teamInPot && teamInPot.name === lastDrawnTeam;

                  return (
                    <div
                      key={potNum}
                      className={`flex items-center justify-between p-2 rounded-xl border text-xs transition-all ${
                        teamInPot
                          ? isThisTeamJustDrawn
                            ? "bg-cyan-950/40 border-cyan-400 text-white animate-pulse-subtle shadow-md shadow-cyan-500/20"
                            : "bg-slate-900/80 border-slate-800 text-slate-200"
                          : "bg-slate-950/40 border-dashed border-slate-800/80 text-slate-500"
                      }`}
                    >
                      <div className="flex items-center gap-2 min-w-0">
                        <span
                          className={`flex items-center justify-center w-5 h-5 rounded text-[10px] font-extrabold border shrink-0 ${potStyle.bg} ${potStyle.text} ${potStyle.border}`}
                        >
                          P{potNum}
                        </span>

                        {teamInPot ? (
                          <div
                            onClick={() => onSelectTeam && onSelectTeam(teamInPot.name)}
                            className="cursor-pointer hover:text-blue-300 transition-colors flex items-center gap-1.5 min-w-0"
                          >
                            <span className="text-sm">
                              {getCountryFlag(teamInPot.country)}
                            </span>
                            <span className="font-bold text-slate-100 truncate text-[11px]">
                              {teamInPot.name}
                            </span>
                          </div>
                        ) : (
                          <span className="text-[10px] italic text-slate-600 font-medium">
                            Undrawn slot
                          </span>
                        )}
                      </div>

                      {teamInPot && (
                        <div className="flex items-center gap-2 shrink-0 ml-2">
                          <span className="text-[10px] text-slate-400 font-mono">
                            {teamInPot.coefficient.toFixed(0)}
                          </span>
                          <span className="text-[9px] px-1.5 py-0.2 rounded bg-slate-800 text-slate-400 border border-slate-700">
                            {teamInPot.country}
                          </span>
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Group Footer Status */}
            <div className="mt-3 pt-2 border-t border-slate-800/60 flex items-center justify-between text-[10px] text-slate-400">
              <span className="flex items-center gap-1">
                <Shield className="w-3 h-3 text-slate-400" />
                <span>Same-Country Protected</span>
              </span>
              {group.teams.length === 4 ? (
                <span className="text-emerald-400 font-bold">✓ Full</span>
              ) : (
                <span className="text-amber-400/80 font-medium">
                  {4 - group.teams.length} open
                </span>
              )}
            </div>
          </div>
        );
      })}
    </div>
  );
}
