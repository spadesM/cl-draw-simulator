"use client";

import React, { useState } from "react";
import { Team } from "@/types";
import { getCountryFlag, POT_COLORS } from "@/lib/countryFlags";
import { Search, ChevronDown, Check } from "lucide-react";

interface TeamSelectorProps {
  teams: Team[];
  selectedTeam: string;
  onSelectTeam: (teamName: string) => void;
}

export function TeamSelector({
  teams,
  selectedTeam,
  onSelectTeam,
}: TeamSelectorProps) {
  const [isOpen, setIsOpen] = useState(false);
  const [search, setSearch] = useState("");
  const [filterPot, setFilterPot] = useState<number | "all">("all");

  const activeTeamObj = teams.find((t) => t.name === selectedTeam);

  const filteredTeams = teams.filter((t) => {
    const matchesPot = filterPot === "all" || t.pot === filterPot;
    const matchesSearch =
      t.name.toLowerCase().includes(search.toLowerCase()) ||
      t.country.toLowerCase().includes(search.toLowerCase());
    return matchesPot && matchesSearch;
  });

  return (
    <div className="relative">
      {/* Selector Trigger Button */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="w-full flex items-center justify-between px-4 py-3 rounded-2xl glass-panel border border-slate-700/80 hover:border-blue-500 transition-all text-left shadow-lg"
      >
        <div className="flex items-center gap-3">
          {activeTeamObj ? (
            <>
              <span className="text-2xl">{getCountryFlag(activeTeamObj.country)}</span>
              <div>
                <div className="flex items-center gap-2">
                  <span className="font-extrabold text-base text-white">
                    {activeTeamObj.name}
                  </span>
                  <span
                    className={`text-[10px] font-bold px-2 py-0.5 rounded border ${
                      POT_COLORS[activeTeamObj.pot]?.bg
                    } ${POT_COLORS[activeTeamObj.pot]?.text} ${
                      POT_COLORS[activeTeamObj.pot]?.border
                    }`}
                  >
                    Pot {activeTeamObj.pot}
                  </span>
                </div>
                <div className="text-xs text-slate-400">
                  {activeTeamObj.country} • UEFA Coeff: {activeTeamObj.coefficient.toFixed(0)}
                </div>
              </div>
            </>
          ) : (
            <span className="text-sm font-semibold text-slate-300">Select a Team...</span>
          )}
        </div>
        <ChevronDown
          className={`w-5 h-5 text-slate-400 transition-transform ${
            isOpen ? "rotate-180 text-blue-400" : ""
          }`}
        />
      </button>

      {/* Dropdown Menu */}
      {isOpen && (
        <>
          <div
            className="fixed inset-0 z-40"
            onClick={() => setIsOpen(false)}
          />
          <div className="absolute top-full left-0 right-0 mt-2 z-50 glass-panel rounded-2xl p-3 border border-slate-700 shadow-2xl backdrop-blur-2xl max-h-96 flex flex-col animate-fadeIn">
            {/* Search & Filter */}
            <div className="space-y-2 pb-2 border-b border-slate-800">
              <div className="relative">
                <Search className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  type="text"
                  placeholder="Search 36 teams..."
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  autoFocus
                  className="w-full bg-slate-900 text-xs text-slate-100 pl-9 pr-3 py-2 rounded-xl border border-slate-700 focus:outline-none focus:border-blue-500"
                />
              </div>

              {/* Pot filters */}
              <div className="flex items-center gap-1 justify-between text-xs">
                <button
                  onClick={() => setFilterPot("all")}
                  className={`px-2.5 py-1 rounded-md text-[11px] font-bold ${
                    filterPot === "all"
                      ? "bg-blue-600 text-white"
                      : "text-slate-400 hover:text-slate-200"
                  }`}
                >
                  All
                </button>
                {[1, 2, 3, 4].map((p) => (
                  <button
                    key={p}
                    onClick={() => setFilterPot(p)}
                    className={`px-2.5 py-1 rounded-md text-[11px] font-bold ${
                      filterPot === p
                        ? "bg-blue-600 text-white"
                        : "text-slate-400 hover:text-slate-200"
                    }`}
                  >
                    Pot {p}
                  </button>
                ))}
              </div>
            </div>

            {/* Teams List */}
            <div className="overflow-y-auto mt-2 space-y-1 pr-1 flex-1">
              {filteredTeams.map((team) => {
                const isSelected = team.name === selectedTeam;
                const potStyle = POT_COLORS[team.pot] || POT_COLORS[1];

                return (
                  <button
                    key={team.name}
                    onClick={() => {
                      onSelectTeam(team.name);
                      setIsOpen(false);
                    }}
                    className={`w-full flex items-center justify-between px-3 py-2 rounded-xl text-left transition-all ${
                      isSelected
                        ? "bg-blue-600/30 border border-blue-500/50 text-white"
                        : "hover:bg-slate-800/80 text-slate-300"
                    }`}
                  >
                    <div className="flex items-center gap-2.5">
                      <span className="text-base">{getCountryFlag(team.country)}</span>
                      <div>
                        <div className="text-xs font-bold text-slate-100 flex items-center gap-2">
                          <span>{team.name}</span>
                          <span
                            className={`text-[9px] px-1.5 py-0.2 rounded border ${potStyle.bg} ${potStyle.text} ${potStyle.border}`}
                          >
                            P{team.pot}
                          </span>
                        </div>
                        <div className="text-[10px] text-slate-400">
                          {team.country} • Coeff {team.coefficient.toFixed(0)}
                        </div>
                      </div>
                    </div>

                    {isSelected && <Check className="w-4 h-4 text-cyan-400" />}
                  </button>
                );
              })}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
