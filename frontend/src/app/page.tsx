"use client";

import React, { useState, useEffect, useRef } from "react";
import confetti from "canvas-confetti";
import {
  LiveDrawState,
  SimulationResponse,
  Team,
  TeamInsights,
  TeamsDataResponse,
  WebSocketMessage,
} from "@/types";
import {
  fetchBaselineSimulations,
  fetchTeamInsights,
  fetchTeamsData,
  getLiveDrawWebSocketUrl,
} from "@/lib/api";
import { Navbar } from "@/components/Navbar";
import { HeatmapMatrix } from "@/components/GlobalOverview/HeatmapMatrix";
import { PotSummaryCards } from "@/components/GlobalOverview/PotSummaryCards";
import { SimulationRunner } from "@/components/GlobalOverview/SimulationRunner";
import { TeamSelector } from "@/components/TeamInsights/TeamSelector";
import { TeamProfileCard } from "@/components/TeamInsights/TeamProfileCard";
import { PotsOpponentsGrid } from "@/components/TeamInsights/PotsOpponentsGrid";
import { LiveAdminController } from "@/components/LiveStudio/LiveAdminController";
import { LiveLeagueTable } from "@/components/LiveStudio/LiveLeagueTable";
import { LiveTeamFocusCard } from "@/components/LiveStudio/LiveTeamFocusCard";
import { RefreshCw, Trophy, AlertTriangle } from "lucide-react";

export default function App() {
  const [activeTab, setActiveTab] = useState<"overview" | "insights" | "studio">(
    "overview"
  );
  const [teamsData, setTeamsData] = useState<TeamsDataResponse | null>(null);
  const [simulationData, setSimulationData] =
    useState<SimulationResponse | null>(null);
  const [liveState, setLiveState] = useState<LiveDrawState | null>(null);
  const [selectedTeamName, setSelectedTeamName] = useState<string>("Real Madrid");
  const [focusedTeamName, setFocusedTeamName] = useState<string>("Real Madrid");
  const [teamInsights, setTeamInsights] = useState<TeamInsights | null>(null);
  const [loadingInsights, setLoadingInsights] = useState(false);
  const [wsConnected, setWsConnected] = useState(false);
  const [lastDrawnTeam, setLastDrawnTeam] = useState<string | undefined>();
  const [initialLoading, setInitialLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const wsRef = useRef<WebSocket | null>(null);

  // 1. Initial Data Fetch
  useEffect(() => {
    async function init() {
      try {
        setInitialLoading(true);
        const [teams, baseline] = await Promise.all([
          fetchTeamsData(),
          fetchBaselineSimulations(),
        ]);
        setTeamsData(teams);
        setSimulationData(baseline);

        // Initialize live state from baseline
        setLiveState({
          meta: baseline.meta,
          drawn_teams: [],
          allocated_matches_count: 0,
          team_fixtures: {},
          matchup_matrix: baseline.matchup_matrix,
          home_matchup_matrix: baseline.home_matchup_matrix,
          away_matchup_matrix: baseline.away_matchup_matrix,
        });
      } catch (err: any) {
        console.error("Initialization error:", err);
        setError("Failed to connect to UCL Draw simulation backend. Ensure the FastAPI server is running on http://localhost:8000.");
      } finally {
        setInitialLoading(false);
      }
    }

    init();
  }, []);

  // 2. Fetch team insights when selected team or live state changes
  useEffect(() => {
    if (!selectedTeamName) return;

    let isMounted = true;
    setLoadingInsights(true);

    const isLive = activeTab === "studio";
    fetchTeamInsights(selectedTeamName, isLive)
      .then((res) => {
        if (isMounted) setTeamInsights(res);
      })
      .catch((err) => {
        console.error("Team insights fetch error:", err);
      })
      .finally(() => {
        if (isMounted) setLoadingInsights(false);
      });

    return () => {
      isMounted = false;
    };
  }, [selectedTeamName, activeTab, liveState?.drawn_teams]);

  // 3. Connect to WebSockets
  useEffect(() => {
    const wsUrl = getLiveDrawWebSocketUrl();
    let socket: WebSocket;
    let reconnectTimeout: NodeJS.Timeout;

    function connect() {
      socket = new WebSocket(wsUrl);

      socket.onopen = () => {
        setWsConnected(true);
        console.log("Connected to Live Draw WebSocket stream");
      };

      socket.onmessage = (event) => {
        try {
          const msg: WebSocketMessage = JSON.parse(event.data);
          if (msg.type === "INIT" && msg.data) {
            setLiveState(msg.data);
          } else if (msg.type === "STATE_UPDATE" && msg.data) {
            setLiveState(msg.data);
            if (msg.last_drawn_team) {
              setLastDrawnTeam(msg.last_drawn_team);

              const count = msg.data.drawn_teams.length;
              if (count === 36 || count % 9 === 0) {
                confetti({
                  particleCount: 80,
                  spread: 60,
                  origin: { y: 0.6 },
                });
              }
            }
          } else if (msg.type === "RESET" && msg.data) {
            setLiveState(msg.data);
            setLastDrawnTeam(undefined);
          }
        } catch (e) {
          console.error("WS parse error:", e);
        }
      };

      socket.onclose = () => {
        setWsConnected(false);
        reconnectTimeout = setTimeout(connect, 3000);
      };

      socket.onerror = () => {
        socket.close();
      };

      wsRef.current = socket;
    }

    connect();

    return () => {
      clearTimeout(reconnectTimeout);
      if (wsRef.current) wsRef.current.close();
    };
  }, []);

  const handleSelectTeamAndNavigate = (teamName: string) => {
    setSelectedTeamName(teamName);
    setActiveTab("insights");
  };

  const handleSimulationComplete = (newSimData: SimulationResponse) => {
    setSimulationData(newSimData);
  };

  const handleDrawEventSuccess = (newState: LiveDrawState) => {
    setLiveState(newState);
  };

  const handleResetSuccess = (newState: LiveDrawState) => {
    setLiveState(newState);
    setLastDrawnTeam(undefined);
  };

  if (initialLoading) {
    return (
      <div className="min-h-screen bg-[#060a17] flex flex-col items-center justify-center text-slate-100">
        <div className="relative flex items-center justify-center w-20 h-20 rounded-3xl bg-gradient-to-tr from-blue-700 via-indigo-600 to-amber-500 shadow-2xl shadow-blue-500/30 mb-6 animate-pulse">
          <Trophy className="w-10 h-10 text-amber-300 drop-shadow" />
        </div>
        <h2 className="text-xl font-extrabold tracking-tight bg-gradient-to-r from-white via-slate-200 to-blue-300 bg-clip-text text-transparent mb-2">
          UCL League Phase Simulator
        </h2>
        <div className="flex items-center gap-2 text-sm text-cyan-400 font-medium">
          <RefreshCw className="w-4 h-4 animate-spin" />
          <span>Solving UEFA League Stage 144-Match Simulation Model...</span>
        </div>
      </div>
    );
  }

  if (error && !teamsData) {
    return (
      <div className="min-h-screen bg-[#060a17] flex flex-col items-center justify-center text-slate-100 p-6">
        <div className="glass-panel p-8 rounded-3xl border border-rose-500/40 max-w-md text-center shadow-2xl">
          <AlertTriangle className="w-12 h-12 text-rose-400 mx-auto mb-4" />
          <h2 className="text-lg font-bold text-white mb-2">
            Backend Connection Notice
          </h2>
          <p className="text-xs text-slate-400 mb-6 leading-relaxed">
            {error}
          </p>
          <button
            onClick={() => window.location.reload()}
            className="px-5 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-500 text-xs font-bold text-white shadow-lg transition-all"
          >
            Retry Connection
          </button>
        </div>
      </div>
    );
  }

  const teams = teamsData?.teams || [];
  const pots = teamsData?.pots || {};
  const currentMatchups =
    activeTab === "studio" && liveState
      ? liveState.matchup_matrix
      : simulationData?.matchup_matrix || {};
  const currentHome =
    activeTab === "studio" && liveState
      ? liveState.home_matchup_matrix
      : simulationData?.home_matchup_matrix;
  const currentAway =
    activeTab === "studio" && liveState
      ? liveState.away_matchup_matrix
      : simulationData?.away_matchup_matrix;

  const drawnCount = liveState?.drawn_teams.length || 0;

  return (
    <div className="min-h-screen flex flex-col justify-between">
      {/* Top Navbar */}
      <Navbar
        activeTab={activeTab}
        onTabChange={setActiveTab}
        wsConnected={wsConnected}
        totalSimulations={simulationData?.meta.valid_simulations || 500}
        drawnTeamsCount={drawnCount}
      />

      {/* Main Content */}
      <main className="max-w-7xl mx-auto w-full px-4 lg:px-8 py-6 flex-1 space-y-6">
        {/* TAB 1: 36x36 GLOBAL OVERVIEW */}
        {activeTab === "overview" && (
          <div className="space-y-6 animate-fadeIn">
            <SimulationRunner
              currentMeta={simulationData?.meta}
              onSimulationComplete={handleSimulationComplete}
            />

            <PotSummaryCards
              pots={pots}
              onSelectTeam={handleSelectTeamAndNavigate}
            />

            <HeatmapMatrix
              teams={teams}
              matchupMatrix={currentMatchups}
              homeMatrix={currentHome}
              awayMatrix={currentAway}
              onSelectTeam={handleSelectTeamAndNavigate}
            />
          </div>
        )}

        {/* TAB 2: TEAM INSIGHTS & 8 OPPONENTS */}
        {activeTab === "insights" && (
          <div className="space-y-6 animate-fadeIn">
            <TeamSelector
              teams={teams}
              selectedTeam={selectedTeamName}
              onSelectTeam={setSelectedTeamName}
            />

            {teamInsights && <TeamProfileCard insights={teamInsights} />}

            {teamInsights && (
              <PotsOpponentsGrid
                opponentsByPot={teamInsights.opponents_by_pot}
                onSelectOpponent={handleSelectTeamAndNavigate}
              />
            )}

            {loadingInsights && (
              <div className="p-8 rounded-2xl glass-panel text-center text-xs text-cyan-300 flex items-center justify-center gap-2">
                <RefreshCw className="w-4 h-4 animate-spin" />
                <span>Calculating League Stage matchup odds for {selectedTeamName}...</span>
              </div>
            )}
          </div>
        )}

        {/* TAB 3: UEFA LIVE DRAW STUDIO */}
        {activeTab === "studio" && liveState && (
          <div className="space-y-6 animate-fadeIn">
            {/* Live Team Spotlight / Focus HUD */}
            {focusedTeamName && (
              <LiveTeamFocusCard
                teams={teams}
                focusedTeamName={focusedTeamName}
                liveState={liveState}
                onSelectFocusedTeam={setFocusedTeamName}
                onClearFocus={() => setFocusedTeamName("")}
              />
            )}

            <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
              {/* Left Admin Bowl Controller (5 cols) */}
              <div className="lg:col-span-5">
                <LiveAdminController
                  pots={pots}
                  liveState={liveState}
                  onDrawEventSuccess={handleDrawEventSuccess}
                  onResetSuccess={handleResetSuccess}
                  onSelectFocusTeam={(team) => setFocusedTeamName(team)}
                />
              </div>

              {/* Right Single League Table (7 cols) */}
              <div className="lg:col-span-7">
                <LiveLeagueTable
                  teams={teams}
                  teamFixtures={liveState.team_fixtures}
                  drawnTeams={liveState.drawn_teams}
                  lastDrawnTeam={lastDrawnTeam}
                  focusedTeamName={focusedTeamName}
                  onSelectTeam={handleSelectTeamAndNavigate}
                  onFocusTeam={(team) => setFocusedTeamName(team)}
                />
              </div>
            </div>

            {/* Bottom Dynamic 36x36 Matchup Heatmap */}
            <HeatmapMatrix
              teams={teams}
              matchupMatrix={liveState.matchup_matrix}
              homeMatrix={liveState.home_matchup_matrix}
              awayMatrix={liveState.away_matchup_matrix}
              onSelectTeam={handleSelectTeamAndNavigate}
            />
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-800/80 py-4 px-4 text-center text-xs text-slate-500">
        <div className="max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-2">
          <span>
            UEFA Champions League 36-Team League Phase Simulator • 8 Opponents per Team • 144 Matches
          </span>
          <span className="text-slate-400">
            Real-time Sub-second Bitmask DFS Constraint Engine & WebSockets
          </span>
        </div>
      </footer>
    </div>
  );
}
