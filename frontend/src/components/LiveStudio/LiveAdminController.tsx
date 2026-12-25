"use client";

import React, { useState, useEffect } from "react";
import { LiveDrawState, Team } from "@/types";
import { getCountryFlag, POT_COLORS } from "@/lib/countryFlags";
import {
  drawTeamLiveEvent,
  resetLiveDrawState,
  startAutoStream,
  stopAutoStream,
  getAutoStreamStatus,
  startUrlPoller,
  stopUrlPoller,
  fetchCuratedFeedSources,
  completeFullDraw,
  loadOfficialDrawResults,
} from "@/lib/api";
import {
  Radio,
  RotateCcw,
  Sparkles,
  Zap,
  CheckCircle2,
  RefreshCw,
  AlertCircle,
  Play,
  Pause,
  Sliders,
  Send,
  Cpu,
  Globe,
  Link,
  Layers,
} from "lucide-react";

interface LiveAdminControllerProps {
  pots: Record<number, Team[]>;
  liveState: LiveDrawState;
  onDrawEventSuccess: (newState: LiveDrawState) => void;
  onResetSuccess: (newState: LiveDrawState) => void;
  onSelectFocusTeam?: (teamName: string) => void;
}

export function LiveAdminController({
  pots,
  liveState,
  onDrawEventSuccess,
  onResetSuccess,
  onSelectFocusTeam,
}: LiveAdminControllerProps) {
  const [selectedPot, setSelectedPot] = useState<number>(1);
  const [selectedTeam, setSelectedTeam] = useState<string>("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Auto-Pilot Stream State
  const [isAutoStreaming, setIsAutoStreaming] = useState(false);
  const [streamInterval, setStreamInterval] = useState<number>(3.0);
  const [streamLoading, setStreamLoading] = useState(false);

  // Live URL Poller State
  const [isUrlPolling, setIsUrlPolling] = useState(false);
  const [customFeedUrl, setCustomFeedUrl] = useState("https://www.uefa.com/uefachampionsleague/draws/");
  const [curatedSources, setCuratedSources] = useState<Array<{ name: string; url: string; type: string }>>([]);

  const drawnTeams = liveState.drawn_teams || [];

  // Poll stream status & fetch sources initially
  useEffect(() => {
    getAutoStreamStatus()
      .then((status) => {
        setIsAutoStreaming(status.is_streaming);
        setIsUrlPolling(status.is_url_polling);
        if (status.active_feed_url) setCustomFeedUrl(status.active_feed_url);
        if (status.interval_seconds) setStreamInterval(status.interval_seconds);
      })
      .catch(() => {});

    fetchCuratedFeedSources()
      .then((sources) => setCuratedSources(sources))
      .catch(() => {});
  }, []);

  // Sync isAutoStreaming if all 36 are drawn
  useEffect(() => {
    if (drawnTeams.length === 36 && (isAutoStreaming || isUrlPolling)) {
      setIsAutoStreaming(false);
      setIsUrlPolling(false);
    }
  }, [drawnTeams.length, isAutoStreaming, isUrlPolling]);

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

  const handleDrawTeamByName = async (teamName: string) => {
    if (!teamName || isSubmitting || isAutoStreaming || isUrlPolling) return;
    setIsSubmitting(true);
    setSelectedTeam(teamName);
    setErrorMsg(null);

    try {
      const newState = await drawTeamLiveEvent(teamName, 300);
      onDrawEventSuccess(newState);
    } catch (err: any) {
      setErrorMsg(err.message || `Failed to draw fixtures for ${teamName}`);
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleDrawTeam = () => {
    if (activeTeamName) {
      handleDrawTeamByName(activeTeamName);
    }
  };

  const handleToggleAutoStream = async () => {
    if (drawnTeams.length === 36) {
      setErrorMsg("All 36 teams have already been drawn! Reset first to run auto-stream.");
      return;
    }

    setStreamLoading(true);
    setErrorMsg(null);

    try {
      if (isAutoStreaming) {
        await stopAutoStream();
        setIsAutoStreaming(false);
      } else {
        if (isUrlPolling) {
          await stopUrlPoller();
          setIsUrlPolling(false);
        }
        await startAutoStream(streamInterval, 200);
        setIsAutoStreaming(true);
      }
    } catch (err: any) {
      setErrorMsg(err.message || "Failed to toggle live auto stream");
    } finally {
      setStreamLoading(false);
    }
  };

  const handleToggleUrlPoller = async () => {
    if (!customFeedUrl) return;
    setStreamLoading(true);
    setErrorMsg(null);

    try {
      if (isUrlPolling) {
        await stopUrlPoller();
        setIsUrlPolling(false);
      } else {
        if (isAutoStreaming) {
          await stopAutoStream();
          setIsAutoStreaming(false);
        }
        await startUrlPoller(customFeedUrl, 3.0, 200);
        setIsUrlPolling(true);
      }
    } catch (err: any) {
      setErrorMsg(err.message || "Failed to start live URL poller");
    } finally {
      setStreamLoading(false);
    }
  };

  const handleReset = async () => {
    if (!confirm("Are you sure you want to reset the live draw to baseline?"))
      return;
    try {
      if (isAutoStreaming) {
        await stopAutoStream();
        setIsAutoStreaming(false);
      }
      if (isUrlPolling) {
        await stopUrlPoller();
        setIsUrlPolling(false);
      }
      const newState = await resetLiveDrawState();
      onResetSuccess(newState);
      setErrorMsg(null);
    } catch (err: any) {
      setErrorMsg(err.message || "Reset failed");
    }
  };

  const handleCompleteAll = async () => {
    if (drawnTeams.length === 36) return;
    setIsSubmitting(true);
    setErrorMsg(null);
    try {
      if (isAutoStreaming) await stopAutoStream();
      if (isUrlPolling) await stopUrlPoller();
      setIsAutoStreaming(false);
      setIsUrlPolling(false);
      const newState = await completeFullDraw();
      onDrawEventSuccess(newState);
    } catch (err: any) {
      setErrorMsg(err.message || "Failed to complete full draw");
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleLoadOfficialDraw = async () => {
    setIsSubmitting(true);
    setErrorMsg(null);
    try {
      if (isAutoStreaming) await stopAutoStream();
      if (isUrlPolling) await stopUrlPoller();
      setIsAutoStreaming(false);
      setIsUrlPolling(false);
      const newState = await loadOfficialDrawResults();
      onDrawEventSuccess(newState);
      onSelectFocusTeam?.("Real Madrid");
    } catch (err: any) {
      setErrorMsg(err.message || "Failed to load official draw results");
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="glass-panel rounded-2xl p-5 border border-slate-800 shadow-2xl flex flex-col justify-between space-y-5">
      {/* Top Header */}
      <div>
        <div className="flex items-center justify-between border-b border-slate-800 pb-3">
          <div className="flex items-center gap-2">
            <div className={`w-2.5 h-2.5 rounded-full ${isAutoStreaming || isUrlPolling ? "bg-emerald-400 animate-ping" : "bg-rose-500 animate-pulse"}`} />
            <h2 className="font-extrabold text-base text-white flex items-center gap-2">
              <Radio className="w-4 h-4 text-amber-400" />
              <span>UEFA Live Draw Control Panel</span>
            </h2>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={handleLoadOfficialDraw}
              disabled={isSubmitting}
              title="Resmi törende çekilen gerçek kura sonuçlarını yükle"
              className="flex items-center gap-1 px-2.5 py-1.5 rounded-xl bg-amber-500/20 hover:bg-amber-500/30 text-amber-300 border border-amber-500/40 text-xs font-bold transition-all shadow"
            >
              <Sparkles className="w-3.5 h-3.5 text-amber-400" />
              <span>🏆 Resmi Kura</span>
            </button>
            {drawnTeams.length < 36 && (
              <button
                onClick={handleCompleteAll}
                disabled={isSubmitting}
                className="flex items-center gap-1 px-2.5 py-1.5 rounded-xl bg-indigo-950/60 hover:bg-indigo-900/80 text-indigo-300 border border-indigo-700/60 text-xs font-semibold transition-all shadow"
              >
                <span>Tümünü Tamamla</span>
              </button>
            )}
            <button
              onClick={handleReset}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-slate-900 hover:bg-rose-950/40 text-slate-300 hover:text-rose-300 border border-slate-700/80 hover:border-rose-500/40 text-xs font-semibold transition-all"
            >
              <RotateCcw className="w-3.5 h-3.5" />
              <span>Reset</span>
            </button>
          </div>
        </div>

        {/* AUTO-PILOT & LIVE FEED CONTROLLER */}
        <div className="mt-4 p-3.5 rounded-xl bg-gradient-to-r from-slate-900/90 via-indigo-950/30 to-slate-900/90 border border-indigo-500/30 shadow-inner space-y-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Sparkles className="w-4 h-4 text-amber-400 animate-pulse" />
              <span className="text-xs font-extrabold text-white">
                Live Auto-Pilot & Feed Sync
              </span>
            </div>
            {isAutoStreaming ? (
              <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-emerald-500/20 text-emerald-300 border border-emerald-500/40 flex items-center gap-1">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-ping" />
                Live Auto-Pilot Active
              </span>
            ) : isUrlPolling ? (
              <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-cyan-500/20 text-cyan-300 border border-cyan-500/40 flex items-center gap-1">
                <span className="w-1.5 h-1.5 rounded-full bg-cyan-400 animate-ping" />
                Listening to Live URL
              </span>
            ) : (
              <span className="text-[10px] text-slate-400 font-mono">Idle / Ready</span>
            )}
          </div>

          <p className="text-[11px] text-slate-400">
            Automatically simulates real ceremony timing (Pot 1 &rarr; Pot 4), recalculating 36&times;36 odds live after each club.
          </p>

          <div className="flex items-center gap-2">
            {/* Speed selection */}
            <div className="flex items-center bg-slate-950 p-1 rounded-lg border border-slate-800 text-[10px] font-bold text-slate-400">
              <span className="px-1.5 text-slate-500">Speed:</span>
              {[1.5, 3.0, 5.0].map((sec) => (
                <button
                  key={sec}
                  disabled={isAutoStreaming}
                  onClick={() => setStreamInterval(sec)}
                  className={`px-2 py-0.5 rounded ${
                    streamInterval === sec
                      ? "bg-blue-600 text-white font-bold shadow"
                      : "hover:text-slate-200"
                  }`}
                >
                  {sec}s
                </button>
              ))}
            </div>

            {/* Auto Stream Play/Pause Button */}
            <button
              onClick={handleToggleAutoStream}
              disabled={streamLoading || (drawnTeams.length === 36 && !isAutoStreaming)}
              className={`flex-1 flex items-center justify-center gap-1.5 py-2 px-3 rounded-xl text-xs font-extrabold transition-all shadow-lg ${
                isAutoStreaming
                  ? "bg-amber-600 hover:bg-amber-500 text-white shadow-amber-600/30"
                  : drawnTeams.length === 36
                  ? "bg-slate-800 text-slate-500 cursor-not-allowed"
                  : "bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-500 hover:to-teal-500 text-white shadow-emerald-500/25 active:scale-95 ring-1 ring-white/20"
              }`}
            >
              {streamLoading ? (
                <RefreshCw className="w-3.5 h-3.5 animate-spin" />
              ) : isAutoStreaming ? (
                <>
                  <Pause className="w-3.5 h-3.5" />
                  <span>Pause Stream</span>
                </>
              ) : (
                <>
                  <Play className="w-3.5 h-3.5 fill-current" />
                  <span>Start Auto-Pilot Stream</span>
                </>
              )}
            </button>
          </div>

          {/* LIVE URL POLLER INPUT */}
          <div className="pt-2 border-t border-slate-800/80 space-y-1.5">
            <div className="flex items-center justify-between text-[10px] text-slate-400">
              <span className="flex items-center gap-1 font-semibold text-slate-300">
                <Globe className="w-3 h-3 text-cyan-400" />
                <span>Live URL / Ticker Ingestion:</span>
              </span>
              <span>Every 3s</span>
            </div>

            <div className="flex gap-1.5">
              <input
                type="text"
                value={customFeedUrl}
                onChange={(e) => setCustomFeedUrl(e.target.value)}
                disabled={isUrlPolling}
                placeholder="Paste UEFA live blog / ticker URL..."
                className="flex-1 bg-slate-950 text-[11px] text-slate-200 px-2.5 py-1.5 rounded-lg border border-slate-800 focus:outline-none focus:border-cyan-400 font-mono truncate"
              />
              <button
                onClick={handleToggleUrlPoller}
                disabled={streamLoading || !customFeedUrl}
                className={`px-3 py-1.5 rounded-lg text-[11px] font-bold transition-all ${
                  isUrlPolling
                    ? "bg-rose-600 hover:bg-rose-500 text-white shadow"
                    : "bg-blue-600 hover:bg-blue-500 text-white shadow"
                }`}
              >
                {isUrlPolling ? "Stop Poller" : "Listen URL"}
              </button>
            </div>
          </div>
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
          <div className="flex items-center justify-between mb-2">
            <label className="text-xs font-bold text-slate-300 uppercase tracking-wider">
              Step 2: Picked Club (Click to Draw 8 Opponents)
            </label>
            <span className="text-[10px] text-cyan-300 font-semibold flex items-center gap-1">
              <Zap className="w-3 h-3 text-amber-400" />
              <span>1-Click Draw</span>
            </span>
          </div>
          {currentPotTeams.length > 0 ? (
            <div className="grid grid-cols-3 gap-2">
              {currentPotTeams.map((team) => {
                const isSelected = team.name === activeTeamName;
                return (
                  <button
                    key={team.name}
                    onClick={() => handleDrawTeamByName(team.name)}
                    disabled={isSubmitting || isAutoStreaming || isUrlPolling}
                    className={`p-2.5 rounded-xl border text-left transition-all relative group hover:scale-[1.02] active:scale-95 ${
                      isSelected
                        ? "bg-blue-600/30 border-cyan-400 text-white shadow-md shadow-cyan-500/20 ring-1 ring-cyan-400/40"
                        : "bg-slate-900/60 border-slate-800 text-slate-300 hover:border-cyan-500/50 hover:bg-slate-800"
                    }`}
                  >
                    <div className="flex items-center justify-between mb-1">
                      <span className="text-base">{getCountryFlag(team.country)}</span>
                      <span className="text-[9px] px-1 py-0.2 rounded bg-amber-500/20 text-amber-300 font-mono font-bold opacity-80 group-hover:opacity-100">
                        Çek ⚡
                      </span>
                    </div>
                    <div className="text-xs font-bold truncate text-white">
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
          <span>Manual Software Draw:</span>
          <span className="text-emerald-400 font-semibold flex items-center gap-1">
            <Sparkles className="w-3.5 h-3.5" />
            <span>Assigns 8 Opponents (2/Pot)</span>
          </span>
        </div>

        <button
          onClick={handleDrawTeam}
          disabled={!activeTeamName || isSubmitting || isAutoStreaming || isUrlPolling}
          className={`w-full flex items-center justify-center gap-2 py-3 rounded-xl text-xs font-extrabold text-white shadow-xl transition-all ${
            !activeTeamName || isSubmitting || isAutoStreaming || isUrlPolling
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
