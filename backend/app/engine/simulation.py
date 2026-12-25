"""
Mass parallel Monte Carlo simulation engine for the 36-team UEFA Champions League League Phase.

Uses concurrent.futures.ProcessPoolExecutor to run thousands of valid 144-match
tournament pairings in parallel across CPU cores.

Aggregates:
  1. 36x36 Matchup probability matrix: P(Team A plays Team B).
  2. 36x36 Home probability matrix: P(Team A plays Team B at Home).
  3. 36x36 Away probability matrix: P(Team A plays Team B Away).
  4. Deep team-specific analytics across Pots 1-4 with coefficient difficulty scores.
"""

from __future__ import annotations

import os
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from typing import Any
import numpy as np
import pandas as pd

from app.core.config import settings
from app.core.teams_data import ALL_TEAMS, NUM_POTS, TEAMS_BY_NAME, TEAMS_BY_POT, Team
from app.engine.pairing_engine import solver


# --------------------------------------------------------------------------- #
#  Worker function (runs in subprocess)
# --------------------------------------------------------------------------- #

from concurrent.futures import ThreadPoolExecutor, as_completed

def _run_league_batch(args: tuple) -> list[list[tuple[int, int]]]:
    """Run a batch of complete 144-match pairings in a single worker."""
    batch_size, seed_offset, allocated_matches = args
    results: list[list[tuple[int, int]]] = []
    for i in range(batch_size):
        matches = solver.solve_full_draw(
            allocated_matches=allocated_matches,
            seed=seed_offset + i * 1337,
        )
        if matches is not None:
            results.append(matches)
    return results


def run_parallel_league_simulations(
    num_simulations: int = 100,
    allocated_matches: list[tuple[int, int]] | None = None,
    num_workers: int | None = None,
) -> list[list[tuple[int, int]]]:
    """
    Run `num_simulations` complete valid 144-match draws.
    """
    if num_workers is None:
        num_workers = min(os.cpu_count() or 4, 8)

    # For fast responsive live updates
    batch_size = max(1, num_simulations // num_workers)
    remainder = num_simulations % num_workers

    batches = []
    seed_offset = 0
    for i in range(num_workers):
        this_batch = batch_size + (1 if i < remainder else 0)
        if this_batch == 0:
            continue
        batches.append((this_batch, seed_offset, allocated_matches))
        seed_offset += this_batch

    all_results: list[list[tuple[int, int]]] = []

    with ThreadPoolExecutor(max_workers=num_workers) as executor:
        futures = [executor.submit(_run_league_batch, b) for b in batches]
        for f in as_completed(futures):
            all_results.extend(f.result())

    return all_results


# --------------------------------------------------------------------------- #
#  Aggregation & 36x36 Matrix Calculations
# --------------------------------------------------------------------------- #

def build_league_matrices(
    results: list[list[tuple[int, int]]],
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Build:
      1. total_matchup_matrix (36x36): P(plays opponent)
      2. home_matchup_matrix (36x36): P(plays opponent at home)
      3. away_matchup_matrix (36x36): P(plays opponent away)
    """
    team_names = [t.name for t in ALL_TEAMS]
    n_teams = len(team_names)
    n = len(results)

    if n == 0:
        empty = pd.DataFrame(0.0, index=team_names, columns=team_names)
        return empty, empty, empty

    total_counts = np.zeros((n_teams, n_teams), dtype=np.int64)
    home_counts = np.zeros((n_teams, n_teams), dtype=np.int64)
    away_counts = np.zeros((n_teams, n_teams), dtype=np.int64)

    for matches in results:
        for h, a in matches:
            home_counts[h, a] += 1
            away_counts[a, h] += 1
            total_counts[h, a] += 1
            total_counts[a, h] += 1

    total_probs = total_counts / n
    home_probs = home_counts / n
    away_probs = away_counts / n

    return (
        pd.DataFrame(total_probs, index=team_names, columns=team_names),
        pd.DataFrame(home_probs, index=team_names, columns=team_names),
        pd.DataFrame(away_probs, index=team_names, columns=team_names),
    )


# --------------------------------------------------------------------------- #
#  Team Insights for 8 Opponents & 4 Pots
# --------------------------------------------------------------------------- #

def compute_league_team_insights(
    team_name: str,
    results: list[list[tuple[int, int]]],
    total_matrix: pd.DataFrame | None = None,
    home_matrix: pd.DataFrame | None = None,
    away_matrix: pd.DataFrame | None = None,
) -> dict[str, Any]:
    """
    Compute deep analytical insights for a specific team in the 36-team League Phase:
      - 8 Opponent probabilities grouped into Pot 1, Pot 2, Pot 3, Pot 4.
      - Home vs Away odds per opponent.
      - Expected Schedule Difficulty (Average sum of 8 opponents' UEFA coefficients).
      - Easiest and Hardest possible opponent draws.
    """
    team = TEAMS_BY_NAME.get(team_name)
    if team is None:
        return {"error": f"Team '{team_name}' not found"}

    if total_matrix is None or home_matrix is None or away_matrix is None:
        total_matrix, home_matrix, away_matrix = build_league_matrices(results)

    n = len(results)
    team_idx = next(i for i, t in enumerate(ALL_TEAMS) if t.name == team_name)

    # Group opponent odds by Pot (1 to 4)
    pot_opponents: dict[str, list[dict[str, Any]]] = {}
    difficulty_scores: list[float] = []

    for pot_num in range(1, NUM_POTS + 1):
        pot_teams = TEAMS_BY_POT[pot_num]
        pot_key = f"Pot {pot_num}"
        pot_list = []

        for opp in pot_teams:
            if opp.name == team_name:
                continue
            p_total = float(total_matrix.loc[team_name, opp.name])
            p_home = float(home_matrix.loc[team_name, opp.name])
            p_away = float(away_matrix.loc[team_name, opp.name])

            pot_list.append({
                "name": opp.name,
                "country": opp.country,
                "pot": opp.pot,
                "coefficient": opp.coefficient,
                "matchup_probability": round(p_total, 6),
                "home_probability": round(p_home, 6),
                "away_probability": round(p_away, 6),
            })

        # Sort by matchup probability descending
        pot_list.sort(key=lambda x: x["matchup_probability"], reverse=True)
        pot_opponents[pot_key] = pot_list

    # Calculate schedule difficulty distribution across all simulations
    if n > 0:
        for matches in results:
            opp_coeff_sum = 0.0
            for h, a in matches:
                if h == team_idx:
                    opp_coeff_sum += ALL_TEAMS[a].coefficient
                elif a == team_idx:
                    opp_coeff_sum += ALL_TEAMS[h].coefficient
            difficulty_scores.append(opp_coeff_sum)

        avg_difficulty = float(np.mean(difficulty_scores))
        min_difficulty = float(np.min(difficulty_scores))
        max_difficulty = float(np.max(difficulty_scores))
    else:
        avg_difficulty = 0.0
        min_difficulty = 0.0
        max_difficulty = 0.0

    return {
        "team": team.to_dict(),
        "total_simulations": n,
        "opponents_by_pot": pot_opponents,
        "schedule_difficulty": {
            "average_coefficient_sum": round(avg_difficulty, 2),
            "easiest_draw_coefficient_sum": round(min_difficulty, 2),
            "hardest_draw_coefficient_sum": round(max_difficulty, 2),
        },
    }


def run_full_league_simulation(
    num_simulations: int = 5_000,
    allocated_matches: list[tuple[int, int]] | None = None,
) -> dict[str, Any]:
    """Execute complete parallel simulation pipeline."""
    start = time.time()
    results = run_parallel_league_simulations(num_simulations, allocated_matches)
    sim_time = time.time() - start

    start_agg = time.time()
    total_matrix, home_matrix, away_matrix = build_league_matrices(results)
    agg_time = time.time() - start_agg

    return {
        "meta": {
            "requested_simulations": num_simulations,
            "valid_simulations": len(results),
            "total_matches_per_draw": 144,
            "simulation_time_seconds": round(sim_time, 3),
            "aggregation_time_seconds": round(agg_time, 3),
            "total_time_seconds": round(sim_time + agg_time, 3),
        },
        "matchup_matrix": total_matrix.round(6).to_dict(orient="index"),
        "home_matchup_matrix": home_matrix.round(6).to_dict(orient="index"),
        "away_matchup_matrix": away_matrix.round(6).to_dict(orient="index"),
    }
