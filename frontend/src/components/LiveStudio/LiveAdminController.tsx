"use client";

import React, { useState } from "react";
import { LiveDrawState, Team } from "@/types";
import { getCountryFlag, POT_COLORS } from "@/lib/countryFlags";
import { drawTeamLiveEvent, resetLiveDrawState } from "@/lib/api";
import {
  Radio,
  RotateCcw,
  Sparkles,
  Zap,
  CheckCircle2,
  RefreshCw,
  AlertCircle,
  Home,
  Plane,
} from "lucide-react";

interface LiveAdminControllerProps {
  pots: Record<number, Team[]>;
  liveState: LiveDrawState;
  onDrawEventSuccess: (newState: LiveDrawState) => void;
  onResetSuccess: (newState: LiveDrawState) => void;
}

export function LiveAdminController({
  pots,
  liveState,
  onDrawEventSuccess,
  onResetSuccess,
}: LiveAdminControllerProps) {
  const [selectedPot, setSelectedPot] = useState<number>(1);
  const [selectedTeam, setSelectedTeam] = useState<string>("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const drawnTeams = liveState.drawn_teams || [];

  // Undrawn teams in selected pot
  const currentPotTeams = (pots[selectedPot] || []).filter(
    (t) => !drawnTeams.includes(t.name)
  );

  // Auto-select first undrawn team if current selection is drawn
  const activeTeamName =
    selectedTeam && currentPotTeams.some((t) => t.name === selectedTeam)
      ? selectedTeam
      : currentPotTeams.length > 0
      ? currentPotTeams[0].name
      : "";

  const handleDrawTeam = async () => {
    if (!activeTeamName || isSubmitting) return;
    setIsSubmitting(true);
    setErrorMsg(null);

    try {
      const newState = await drawTeamLiveEvent(activeTeamName, 300);
      onDrawEventSuccess(newState);
    } catch (err: any) {
      setErrorMsg(err.message || "Failed to draw fixtures for team");
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleReset = async () => {
    if (!confirm("Are you sure you want to reset the live draw to baseline?"))
      return;
    try {
      const newState = await resetLiveDrawState();
      onResetSuccess(newState);
      setErrorMsg(null);
    } catch (err: any) {
      setErrorMsg(err.message || "Reset failed");
    }
  };

  return (
    <div className="glass-panel rounded-2xl p-5 border border-slate-800 shadow-2xl flex flex-col justify-between space-y-5">
      {/* Top Header */}
      <div>
        <div className="flex items-center justify-between border-b border-slate-800 pb-3">
          <div className="flex items-center gap-2">
            <div className="w-2.5 h-2.5 rounded-full bg-rose-500 animate-pulse" />
            <h2 className="font-extrabold text-base text-white flex items-center gap-2">
              <Radio className="w-4 h-4 text-amber-400" />
              <span>UEFA Live Draw Control Panel</span>
            </h2>
          </div>
          <button
            onClick={handleReset}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-slate-900 hover:bg-rose-950/40 text-slate-300 hover:text-rose-300 border border-slate-700/80 hover:border-rose-500/40 text-xs font-semibold transition-all"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            <span>Reset Kura</span>
          </button>
        </div>

        {/* Step 1: Pot Selection */}
        <div className="mt-4">
          <label className="text-xs font-bold text-slate-300 uppercase tracking-wider block mb-2">
            Step 1: Select Active Seeding Pot
          </label>
          <div className="grid grid-cols-4 gap-2">
            {[1, 2, 3, 4].map((p) => {
              const count = (pots[p] || []).filter(
                (t) => !drawnTeams.includes(t.name)
              ).length;
              const isCurrent = selectedPot === p;

              return (
                <button
                  key={p}
                  onClick={() => setSelectedPot(p)}
                  className={`py-2 px-2 rounded-xl text-xs font-bold border transition-all text-center ${
                    isCurrent
                      ? "bg-gradient-to-r from-blue-600 to-indigo-600 border-blue-400 text-white shadow-lg shadow-blue-500/20 ring-1 ring-white/20"
                      : "bg-slate-900/80 border-slate-800 text-slate-300 hover:border-slate-700"
                  }`}
                >
                  <div>Pot {p}</div>
                  <div
                    className={`text-[10px] ${
                      count === 0 ? "text-emerald-400 font-semibold" : "text-slate-400"
                    }`}
                  >
                    {count === 0 ? "Complete" : `${count} undrawn`}
                  </div>
                </button>
              );
            })}
          </div>
        </div>

        {/* Step 2: Pick Undrawn Team */}
        <div className="mt-4">
          <label className="text-xs font-bold text-slate-300 uppercase tracking-wider block mb-2">
            Step 2: Select Picked Club (Physical Ball)
          </label>
          {currentPotTeams.length > 0 ? (
            <div className="grid grid-cols-3 gap-2">
              {currentPotTeams.map((team) => {
                const isSelected = team.name === activeTeamName;
                return (
                  <button
                    key={team.name}
                    onClick={() => setSelectedTeam(team.name)}
                    className={`p-2.5 rounded-xl border text-left transition-all ${
                      isSelected
                        ? "bg-blue-600/30 border-cyan-400 text-white shadow-md shadow-cyan-500/20 ring-1 ring-cyan-400/40"
                        : "bg-slate-900/60 border-slate-800 text-slate-300 hover:border-slate-700"
                    }`}
                  >
                    <div className="text-base mb-1">
                      {getCountryFlag(team.country)}
                    </div>
                    <div className="text-xs font-bold truncate">
                      {team.name}
                    </div>
                    <div className="text-[10px] text-slate-400">
                      {team.country}
                    </div>
                  </button>
                );
              })}
            </div>
          ) : (
            <div className="p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-300 text-xs text-center font-bold">
              ✓ All Pot {selectedPot} clubs have had their 8 opponents drawn!
            </div>
          )}
        </div>

        {/* Error message */}
        {errorMsg && (
          <div className="mt-3 p-3 rounded-xl bg-rose-500/15 border border-rose-500/30 text-rose-300 text-xs flex items-center gap-2">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{errorMsg}</span>
          </div>
        )}
      </div>

      {/* Action Button: Draw 8 Opponents */}
      <div className="pt-4 border-t border-slate-800 space-y-3">
        <div className="flex items-center justify-between text-xs text-slate-400">
          <span>Automated Software Draw:</span>
          <span className="text-emerald-400 font-semibold flex items-center gap-1">
            <Sparkles className="w-3.5 h-3.5" />
            <span>Assigns 8 Opponents (2/Pot)</span>
          </span>
        </div>

        <button
          onClick={handleDrawTeam}
          disabled={!activeTeamName || isSubmitting}
          className={`w-full flex items-center justify-center gap-2 py-3 rounded-xl text-xs font-extrabold text-white shadow-xl transition-all ${
            !activeTeamName || isSubmitting
              ? "bg-slate-800 text-slate-500 cursor-not-allowed border border-slate-700"
              : "bg-gradient-to-r from-cyan-500 via-blue-600 to-indigo-600 hover:from-cyan-400 hover:to-indigo-500 shadow-cyan-500/25 active:scale-95 ring-1 ring-white/20"
          }`}
        >
          {isSubmitting ? (
            <>
              <RefreshCw className="w-4 h-4 animate-spin text-cyan-200" />
              <span>Calculating Legal Fixtures for {activeTeamName}...</span>
            </>
          ) : (
            <>
              <Zap className="w-4 h-4 text-amber-300 fill-amber-300" />
              <span>
                Draw 8 Opponents for {activeTeamName || "Club"}
              </span>
            </>
          )}
        </button>
      </div>
    </div>
  );
}
