"use client";

import React, { useState } from "react";
import { Team } from "@/types";
import { getCountryFlag, getProbabilityColor, POT_COLORS } from "@/lib/countryFlags";
import { Activity, ArrowRight, Sparkles } from "lucide-react";

interface LiveProbabilityStreamProps {
  teams: Team[];
  fixedAssignments: Record<string, number>;
  probabilityMatrix: Record<string, Record<string, number>>;
  lastDrawnTeam?: string;
  onSelectTeam: (teamName: string) => void;
}

const GROUP_LETTERS = ["A", "B", "C", "D", "E", "F", "G", "H", "I"];

export function LiveProbabilityStream({
  teams,
  fixedAssignments,
  probabilityMatrix,
  lastDrawnTeam,
  onSelectTeam,
}: LiveProbabilityStreamProps) {
  const [filterPot, setFilterPot] = useState<number | "undrawn">("undrawn");

  const displayedTeams = teams.filter((team) => {
    const isDrawn = fixedAssignments[team.name] !== undefined;
    if (filterPot === "undrawn") return !isDrawn;
    return team.pot === filterPot;
  });

  return (
    <div className="glass-panel rounded-2xl p-5 border border-slate-800 shadow-xl">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-4">
        <div>
          <div className="flex items-center gap-2">
            <Activity className="w-4 h-4 text-cyan-400" />
            <h3 className="font-bold text-sm text-white">
              Dynamic Live Probability Stream
            </h3>
          </div>
          <p className="text-[11px] text-slate-400">
            Real-time percentage probabilities recalculated via parallel Monte Carlo after each draw placement.
          </p>
        </div>

        {/* Filter Pills */}
        <div className="flex items-center bg-slate-900 p-0.5 rounded-lg border border-slate-800 text-xs">
          <button
            onClick={() => setFilterPot("undrawn")}
            className={`px-2.5 py-1 rounded-md font-bold text-[11px] ${
              filterPot === "undrawn"
                ? "bg-blue-600 text-white shadow"
                : "text-slate-400 hover:text-slate-200"
            }`}
          >
            Undrawn ({teams.filter((t) => fixedAssignments[t.name] === undefined).length})
          </button>
          {[1, 2, 3, 4].map((p) => (
            <button
              key={p}
              onClick={() => setFilterPot(p)}
              className={`px-2 py-1 rounded-md font-bold text-[11px] ${
                filterPot === p
                  ? "bg-blue-600 text-white shadow"
                  : "text-slate-400 hover:text-slate-200"
              }`}
            >
              P{p}
            </button>
          ))}
        </div>
      </div>

      {/* Grid Table */}
      <div className="overflow-x-auto rounded-xl border border-slate-800">
        <table className="w-full text-left border-collapse text-xs">
          <thead>
            <tr className="bg-slate-900 text-slate-300 border-b border-slate-800">
              <th className="py-2 px-3 font-bold sticky left-0 z-20 bg-slate-900 w-44">
                Team
              </th>
              <th className="py-2 px-1 font-bold text-center w-10">Pot</th>
              {GROUP_LETTERS.map((letter) => (
                <th
                  key={letter}
                  className="py-2 px-1 font-bold text-center w-14 text-slate-300 border-l border-slate-800"
                >
                  Grp {letter}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60 font-mono text-[11px]">
            {displayedTeams.map((team) => {
              const potStyle = POT_COLORS[team.pot] || POT_COLORS[1];
              const isFixed = fixedAssignments[team.name] !== undefined;
              const assignedGroup = fixedAssignments[team.name];
              const probs = probabilityMatrix[team.name] || {};

              return (
                <tr
                  key={team.name}
                  onClick={() => onSelectTeam(team.name)}
                  className="hover:bg-slate-800/40 cursor-pointer transition-colors"
                >
                  <td className="py-2 px-3 sticky left-0 z-10 bg-slate-950/90 font-sans border-r border-slate-800">
                    <div className="flex items-center gap-2">
                      <span>{getCountryFlag(team.country)}</span>
                      <span className="font-bold text-slate-100 truncate">
                        {team.name}
                      </span>
                    </div>
                  </td>

                  <td className="py-2 px-1 text-center font-sans">
                    <span
                      className={`inline-block px-1 py-0.2 rounded text-[9px] font-bold border ${potStyle.bg} ${potStyle.text} ${potStyle.border}`}
                    >
                      P{team.pot}
                    </span>
                  </td>

                  {GROUP_LETTERS.map((letter, gi) => {
                    const prob = probs[letter] ?? 0;
                    const cellColor = getProbabilityColor(prob);
                    const isAssignedHere = isFixed && assignedGroup === gi;

                    return (
                      <td
                        key={letter}
                        className={`py-1.5 px-1 text-center border-l border-slate-800/50 ${cellColor} ${
                          isAssignedHere ? "ring-2 ring-emerald-400 font-black" : ""
                        }`}
                      >
                        {isAssignedHere ? (
                          <span className="text-emerald-300 font-bold">100%</span>
                        ) : prob > 0 ? (
                          <span>{(prob * 100).toFixed(1)}%</span>
                        ) : (
                          <span className="text-slate-700">0%</span>
                        )}
                      </td>
                    );
                  })}
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
