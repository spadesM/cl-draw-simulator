"use client";

import React from "react";
import { Team } from "@/types";
import { getCountryFlag, POT_COLORS } from "@/lib/countryFlags";
import { Shield, Sparkles, Home, Plane } from "lucide-react";

interface PotSummaryCardsProps {
  pots: Record<number, Team[]>;
  onSelectTeam: (teamName: string) => void;
}

export function PotSummaryCards({ pots, onSelectTeam }: PotSummaryCardsProps) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
      {[1, 2, 3, 4].map((potNum) => {
        const teams = pots[potNum] || [];
        const colorStyle = POT_COLORS[potNum] || POT_COLORS[1];
        const avgCoeff =
          teams.length > 0
            ? teams.reduce((acc, t) => acc + t.coefficient, 0) / teams.length
            : 0;

        return (
          <div
            key={potNum}
            className="glass-panel glass-panel-hover rounded-2xl p-4 border transition-all duration-300 flex flex-col justify-between"
          >
            {/* Pot Header */}
            <div>
              <div className="flex items-center justify-between border-b border-slate-800 pb-3 mb-3">
                <div className="flex items-center gap-2">
                  <span
                    className={`flex items-center justify-center w-7 h-7 rounded-lg text-xs font-extrabold border ${colorStyle.bg} ${colorStyle.text} ${colorStyle.border}`}
                  >
                    P{potNum}
                  </span>
                  <div>
                    <h3 className="font-bold text-sm text-white">Pot {potNum}</h3>
                    <p className="text-[10px] text-slate-400">
                      {teams.length} Seeded Teams
                    </p>
                  </div>
                </div>

                <div className="text-right">
                  <div className="text-[10px] text-slate-400 uppercase font-semibold">
                    Avg Coeff
                  </div>
                  <div className="font-mono text-xs font-bold text-slate-200">
                    {avgCoeff.toFixed(1)}
                  </div>
                </div>
              </div>

              {/* Team list */}
              <div className="space-y-1.5">
                {teams.map((team) => (
                  <button
                    key={team.name}
                    onClick={() => onSelectTeam(team.name)}
                    className="w-full flex items-center justify-between px-2.5 py-1.5 rounded-lg bg-slate-900/60 hover:bg-slate-800/80 border border-slate-800/80 hover:border-slate-700 text-left transition-all group"
                  >
                    <div className="flex items-center gap-2 min-w-0">
                      <span className="text-sm">{getCountryFlag(team.country)}</span>
                      <span className="text-xs font-medium text-slate-200 group-hover:text-blue-300 truncate transition-colors">
                        {team.name}
                      </span>
                    </div>
                    <span className="font-mono text-[10px] text-slate-400 font-semibold group-hover:text-slate-300 ml-2 shrink-0">
                      {team.coefficient.toFixed(0)}
                    </span>
                  </button>
                ))}
              </div>
            </div>

            {/* Pot Allocation Rule */}
            <div className="mt-3 pt-2.5 border-t border-slate-800/60 flex items-center justify-between text-[10px] text-slate-400">
              <span className="flex items-center gap-1.5 text-cyan-300 font-semibold">
                <span>Draws: 2 Teams</span>
              </span>
              <div className="flex items-center gap-2 text-slate-400">
                <span className="flex items-center gap-0.5">
                  <Home className="w-3 h-3 text-emerald-400" /> 1 Home
                </span>
                <span className="flex items-center gap-0.5">
                  <Plane className="w-3 h-3 text-blue-400" /> 1 Away
                </span>
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}
