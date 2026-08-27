"use client";

import React from "react";
import { OpponentOdds } from "@/types";
import { getCountryFlag, POT_COLORS } from "@/lib/countryFlags";
import { Home, Plane, ShieldAlert, Sparkles, TrendingUp } from "lucide-react";

interface PotsOpponentsGridProps {
  opponentsByPot: Record<string, OpponentOdds[]>;
  onSelectOpponent: (teamName: string) => void;
}

export function PotsOpponentsGrid({
  opponentsByPot,
  onSelectOpponent,
}: PotsOpponentsGridProps) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
      {[1, 2, 3, 4].map((potNum) => {
        const potKey = `Pot ${potNum}`;
        const opponents = opponentsByPot[potKey] || [];
        const colorStyle = POT_COLORS[potNum] || POT_COLORS[1];

        return (
          <div
            key={potKey}
            className="glass-panel rounded-2xl p-4 border border-slate-800 shadow-xl flex flex-col justify-between"
          >
            {/* Header */}
            <div>
              <div className="flex items-center justify-between border-b border-slate-800 pb-3 mb-3">
                <div className="flex items-center gap-2">
                  <span
                    className={`flex items-center justify-center w-7 h-7 rounded-lg text-xs font-extrabold border ${colorStyle.bg} ${colorStyle.text} ${colorStyle.border}`}
                  >
                    P{potNum}
                  </span>
                  <div>
                    <h3 className="font-bold text-sm text-white">{potKey} Candidates</h3>
                    <p className="text-[10px] text-slate-400">
                      Selects exactly 2 opponents
                    </p>
                  </div>
                </div>

                <div className="text-[10px] px-2 py-0.5 rounded bg-slate-900 border border-slate-800 text-cyan-300 font-semibold font-mono">
                  1 Home • 1 Away
                </div>
              </div>

              {/* Opponent list */}
              <div className="space-y-2">
                {opponents.map((opp, idx) => {
                  const isBlocked = opp.matchup_probability === 0;
                  const isTop2 = idx < 2 && !isBlocked;

                  return (
                    <div
                      key={opp.name}
                      onClick={() => onSelectOpponent(opp.name)}
                      className={`p-2 rounded-xl border text-xs transition-all cursor-pointer group ${
                        isBlocked
                          ? "bg-rose-950/20 border-rose-900/40 text-slate-500 opacity-60"
                          : isTop2
                          ? "bg-slate-900/90 border-cyan-500/40 text-slate-100 hover:border-cyan-400 shadow-sm"
                          : "bg-slate-900/60 border-slate-800 text-slate-300 hover:border-slate-700"
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-2 min-w-0">
                          <span className="text-sm">{getCountryFlag(opp.country)}</span>
                          <span className="font-bold text-slate-100 group-hover:text-cyan-300 truncate text-[11px]">
                            {opp.name}
                          </span>
                        </div>

                        {/* Total Odds */}
                        <div className="text-right shrink-0 ml-2">
                          <span
                            className={`font-mono text-xs font-bold ${
                              isBlocked
                                ? "text-rose-400"
                                : isTop2
                                ? "text-cyan-300"
                                : "text-slate-300"
                            }`}
                          >
                            {isBlocked ? "0%" : `${(opp.matchup_probability * 100).toFixed(1)}%`}
                          </span>
                        </div>
                      </div>

                      {/* Sub-info: Home / Away odds & coefficient */}
                      {!isBlocked && (
                        <div className="flex items-center justify-between text-[10px] text-slate-400 mt-1.5 pt-1.5 border-t border-slate-800/60 font-mono">
                          <div className="flex items-center gap-2">
                            <span className="flex items-center gap-0.5 text-emerald-400/90">
                              <Home className="w-2.5 h-2.5" />
                              {(opp.home_probability * 100).toFixed(0)}%
                            </span>
                            <span className="flex items-center gap-0.5 text-blue-400/90">
                              <Plane className="w-2.5 h-2.5" />
                              {(opp.away_probability * 100).toFixed(0)}%
                            </span>
                          </div>
                          <span className="text-slate-500">{opp.country}</span>
                        </div>
                      )}

                      {isBlocked && (
                        <div className="text-[9px] text-rose-400 mt-1 flex items-center gap-1 font-semibold">
                          <ShieldAlert className="w-3 h-3" />
                          <span>Same country constraint</span>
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
  );
}
