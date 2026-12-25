"""
In-memory Application State Store for the 36-Team UEFA League Phase.
"""

from __future__ import annotations

import asyncio
from typing import Any
import pandas as pd

from app.core.teams_data import ALL_TEAMS, NUM_POTS, TEAMS_BY_NAME, TEAMS_BY_POT, Team
from app.engine.pairing_engine import solver
from app.engine.simulation import (
    build_league_matrices,
    compute_league_team_insights,
    run_parallel_league_simulations,
)


class AppState:
    """Singleton in-memory store for baseline data and active live draw fixtures."""

    def __init__(self) -> None:
        self.is_initialized: bool = False

        # Baseline Data
        self.baseline_simulations: list[list[tuple[int, int]]] = []
        self.baseline_total_matrix: pd.DataFrame = pd.DataFrame()
        self.baseline_home_matrix: pd.DataFrame = pd.DataFrame()
        self.baseline_away_matrix: pd.DataFrame = pd.DataFrame()
        self.baseline_meta: dict[str, Any] = {}

        # Live Draw Active State
        self.live_allocated_matches: list[tuple[int, int]] = []
        self.live_drawn_teams: list[str] = []
        self.live_simulations: list[list[tuple[int, int]]] = []
        self.live_total_matrix: pd.DataFrame = pd.DataFrame()
        self.live_home_matrix: pd.DataFrame = pd.DataFrame()
        self.live_away_matrix: pd.DataFrame = pd.DataFrame()
        self.live_meta: dict[str, Any] = {}

        self._lock = asyncio.Lock()

    def initialize_baseline(self, num_simulations: int = 1_000) -> None:
        """Run and cache baseline simulation dataset for 36-team league phase."""
        import time

        start_time = time.time()
        results = run_parallel_league_simulations(num_simulations=num_simulations)
        sim_time = time.time() - start_time

        start_agg = time.time()
        total_matrix, home_matrix, away_matrix = build_league_matrices(results)
        agg_time = time.time() - start_agg

        self.baseline_simulations = results
        self.baseline_total_matrix = total_matrix
        self.baseline_home_matrix = home_matrix
        self.baseline_away_matrix = away_matrix
        self.baseline_meta = {
            "requested_simulations": num_simulations,
            "valid_simulations": len(results),
            "total_matches_per_draw": 144,
            "simulation_time_seconds": round(sim_time, 3),
            "aggregation_time_seconds": round(agg_time, 3),
            "total_time_seconds": round(sim_time + agg_time, 3),
        }

        self.is_initialized = True
        self.load_official_preset()

    def reset_live_state(self) -> None:
        """Reset live draw state back to 0 fixed fixtures and restore baseline stats."""
        self.live_allocated_matches = []
        self.live_drawn_teams = []
        self.live_simulations = list(self.baseline_simulations)
        self.live_total_matrix = self.baseline_total_matrix.copy()
        self.live_home_matrix = self.baseline_home_matrix.copy()
        self.live_away_matrix = self.baseline_away_matrix.copy()
        self.live_meta = dict(self.baseline_meta)

    def load_official_preset(self) -> dict[str, Any]:
        """
        Preload the official Champions League draw results for Real Madrid,
        Man City, Barcelona, Arsenal and solve all 36 teams completely.
        """
        import time

        self.reset_live_state()

        # Official match pairs (home_name, away_name)
        official_pairs = [
            # Real Madrid matches
            ("Real Madrid", "Internazionale"),
            ("Arsenal", "Real Madrid"),
            ("Real Madrid", "PSV"),
            ("Roma", "Real Madrid"),
            ("Real Madrid", "Leipzig"),
            ("Shakhtar", "Real Madrid"),
            ("Real Madrid", "LASK"),
            ("AEK", "Real Madrid"),
            # Man City matches
            ("Man City", "Paris SG"),
            ("Barcelona", "Man City"),
            ("Man City", "Sporting CP"),
            ("Porto", "Man City"),
            ("Man City", "Napoli"),
            ("Leipzig", "Man City"),
            ("Man City", "AEK"),
            ("Lens", "Man City"),
            # Barcelona matches
            ("Barcelona", "Aston Villa"),
            ("Sporting CP", "Barcelona"),
            ("Barcelona", "Feyenoord"),
            ("Galatasaray", "Barcelona"),
            ("Barcelona", "Como"),
            ("Sabah", "Barcelona"),
            # Arsenal matches
            ("Arsenal", "Dortmund"),
            ("Real Betis", "Arsenal"),
            ("Arsenal", "Lille"),
            ("Napoli", "Arsenal"),
            ("Arsenal", "Sabah"),
            ("Slavia", "Arsenal"),
        ]

        for h_name, a_name in official_pairs:
            try:
                h_idx = next(i for i, t in enumerate(ALL_TEAMS) if t.name == h_name)
                a_idx = next(i for i, t in enumerate(ALL_TEAMS) if t.name == a_name)
                match = (h_idx, a_idx)
                if match not in self.live_allocated_matches:
                    self.live_allocated_matches.append(match)
            except StopIteration:
                pass

        # Solve complete 144-match draw extending these official matches
        full_draw = solver.solve_full_draw(
            allocated_matches=self.live_allocated_matches,
            seed=42,
        )
        if full_draw is not None:
            self.live_allocated_matches = list(full_draw)
            self.live_drawn_teams = [t.name for t in ALL_TEAMS]
            self.live_simulations = [list(full_draw)]
            total_matrix, home_matrix, away_matrix = build_league_matrices([full_draw])
            self.live_total_matrix = total_matrix
            self.live_home_matrix = home_matrix
            self.live_away_matrix = away_matrix
            self.live_meta = {
                "drawn_teams_count": 36,
                "allocated_matches_count": 144,
                "requested_simulations": 1,
                "valid_simulations": 1,
                "total_matches_per_draw": 144,
                "status": "OFFICIAL_PRESET_LOADED",
            }

        return self.get_live_state_dict()

    def draw_team_fixtures_live(
        self,
        team_name: str,
        num_simulations: int = 500,
    ) -> dict[str, Any]:
        """
        UEFA Live Draw Action:
        Draws the 8 opponents (2 from Pot 1, 2 from Pot 2, 2 from Pot 3, 2 from Pot 4; 1H, 1A each)
        for `team_name` using the solver with lookahead to prevent dead-ends.
        Then re-simulates remaining 144 matches and updates live state.
        """
        import time

        team_idx = next(i for i, t in enumerate(ALL_TEAMS) if t.name == team_name)

        # Solve a valid full draw extending existing allocated matches
        new_draw = solver.solve_full_draw(
            allocated_matches=self.live_allocated_matches,
            seed=int(time.time() * 1000) % 1000000,
        )
        if new_draw is None:
            raise ValueError(f"Cannot find valid draw configuration for {team_name}")

        # Extract all matches involving team_idx from new_draw and add to live_allocated_matches
        team_matches = [m for m in new_draw if m[0] == team_idx or m[1] == team_idx]
        for m in team_matches:
            if m not in self.live_allocated_matches:
                self.live_allocated_matches.append(m)

        if team_name not in self.live_drawn_teams:
            self.live_drawn_teams.append(team_name)

        # Re-simulate remaining tournament pairings
        start_time = time.time()
        results = run_parallel_league_simulations(
            num_simulations=num_simulations,
            allocated_matches=self.live_allocated_matches,
        )
        sim_time = time.time() - start_time

        start_agg = time.time()
        total_matrix, home_matrix, away_matrix = build_league_matrices(results)
        agg_time = time.time() - start_agg

        self.live_simulations = results
        self.live_total_matrix = total_matrix
        self.live_home_matrix = home_matrix
        self.live_away_matrix = away_matrix
        self.live_meta = {
            "drawn_teams_count": len(self.live_drawn_teams),
            "allocated_matches_count": len(self.live_allocated_matches),
            "requested_simulations": num_simulations,
            "valid_simulations": len(results),
            "total_matches_per_draw": 144,
            "simulation_time_seconds": round(sim_time, 3),
            "aggregation_time_seconds": round(agg_time, 3),
            "total_time_seconds": round(sim_time + agg_time, 3),
        }

        return self.get_live_state_dict()

    def set_exact_team_fixtures(
        self,
        team_name: str,
        opponents: list[dict[str, str]],
        num_simulations: int = 100,
    ) -> dict[str, Any]:
        """
        Set exact real-life drawn fixtures for a specific team, lock them,
        and re-simulate remaining matches across the tournament.
        Each item in opponents is {"name": str, "location": "Home" | "Away"}.
        """
        import time

        team_idx = next(i for i, t in enumerate(ALL_TEAMS) if t.name == team_name)

        # Remove any existing matches for team_idx
        self.live_allocated_matches = [
            m for m in self.live_allocated_matches
            if m[0] != team_idx and m[1] != team_idx
        ]

        # Add specified exact matches
        for opp in opponents:
            opp_idx = next(i for i, t in enumerate(ALL_TEAMS) if t.name == opp["name"])
            if opp["location"] == "Home":
                match = (team_idx, opp_idx)
            else:
                match = (opp_idx, team_idx)
            if match not in self.live_allocated_matches:
                self.live_allocated_matches.append(match)

        if team_name not in self.live_drawn_teams:
            self.live_drawn_teams.append(team_name)

        # Re-simulate remaining tournament pairings
        start_time = time.time()
        results = run_parallel_league_simulations(
            num_simulations=num_simulations,
            allocated_matches=self.live_allocated_matches,
        )
        sim_time = time.time() - start_time

        start_agg = time.time()
        total_matrix, home_matrix, away_matrix = build_league_matrices(results)
        agg_time = time.time() - start_agg

        self.live_simulations = results
        self.live_total_matrix = total_matrix
        self.live_home_matrix = home_matrix
        self.live_away_matrix = away_matrix
        self.live_meta = {
            "drawn_teams_count": len(self.live_drawn_teams),
            "allocated_matches_count": len(self.live_allocated_matches),
            "requested_simulations": num_simulations,
            "valid_simulations": len(results),
            "total_matches_per_draw": 144,
            "simulation_time_seconds": round(sim_time, 3),
            "aggregation_time_seconds": round(agg_time, 3),
            "total_time_seconds": round(sim_time + agg_time, 3),
        }

        return self.get_live_state_dict()

    def complete_full_draw(self, seed: int | None = None) -> dict[str, Any]:
        """Complete all 36 teams and all 144 matches in one shot with full UEFA validity."""
        new_draw = solver.solve_full_draw(
            allocated_matches=self.live_allocated_matches,
            seed=seed,
        )
        if new_draw is None:
            raise ValueError("Cannot find valid completion for current draw state")

        self.live_allocated_matches = list(new_draw)
        self.live_drawn_teams = [t.name for t in ALL_TEAMS]
        self.live_simulations = [list(new_draw)]
        total_matrix, home_matrix, away_matrix = build_league_matrices([new_draw])
        self.live_total_matrix = total_matrix
        self.live_home_matrix = home_matrix
        self.live_away_matrix = away_matrix
        self.live_meta = {
            "drawn_teams_count": 36,
            "allocated_matches_count": 144,
            "requested_simulations": 1,
            "valid_simulations": 1,
            "total_matches_per_draw": 144,
            "status": "COMPLETED",
        }
        return self.get_live_state_dict()

    def get_live_state_dict(self) -> dict[str, Any]:
        """Return the current live draw state serialized for API / WebSockets."""
        # Compute team fixtures table
        team_fixtures: dict[str, dict[str, list[dict[str, Any]]]] = {}
        for i, team in enumerate(ALL_TEAMS):
            team_fixtures[team.name] = solver.get_opponents_for_team(
                self.live_allocated_matches, i
            )

        return {
            "meta": self.live_meta,
            "drawn_teams": self.live_drawn_teams,
            "allocated_matches_count": len(self.live_allocated_matches),
            "team_fixtures": team_fixtures,
            "matchup_matrix": self.live_total_matrix.round(6).to_dict(orient="index"),
            "home_matchup_matrix": self.live_home_matrix.round(6).to_dict(orient="index"),
            "away_matchup_matrix": self.live_away_matrix.round(6).to_dict(orient="index"),
        }

    def get_team_insights(self, team_name: str, live: bool = False) -> dict[str, Any]:
        """Compute team analytics for either baseline or active live state."""
        results = self.live_simulations if live else self.baseline_simulations
        total_matrix = self.live_total_matrix if live else self.baseline_total_matrix
        home_matrix = self.live_home_matrix if live else self.baseline_home_matrix
        away_matrix = self.live_away_matrix if live else self.baseline_away_matrix

        return compute_league_team_insights(
            team_name=team_name,
            results=results,
            total_matrix=total_matrix,
            home_matrix=home_matrix,
            away_matrix=away_matrix,
        )


state = AppState()
