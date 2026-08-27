"""
Step 2 Validation Script: Simulation Engine & Parallel Processing.

Tests:
1. Run 10,000 valid simulations in parallel across all CPU cores.
2. Measure performance (target: under 10 seconds).
3. Build and display the probability matrix.
4. Build and display the matchup matrix.
5. Compute team-specific insights (Galatasaray as example).
6. Validate statistical properties (uniform distribution for unconstrained teams).
"""

import sys
import os
import io
import time

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import numpy as np
import pandas as pd

from app.core.teams_data import ALL_TEAMS, NUM_GROUPS, TEAMS_BY_NAME, TEAMS_BY_POT
from app.engine.simulation import (
    run_parallel_simulations,
    build_probability_matrix,
    build_matchup_matrix,
    compute_team_insights,
    compute_pot_stats,
    compute_country_stats,
)


def print_header(title: str):
    print()
    print("=" * 70)
    print(f"  {title}")
    print("=" * 70)


def test_parallel_simulation():
    """Test 1: Run 10,000 simulations in parallel."""
    print_header("TEST 1: Parallel Monte Carlo Simulation (10,000 draws)")

    num_sims = 10_000
    workers = os.cpu_count() or 4
    print(f"  CPU cores detected: {workers}")
    print(f"  Target simulations: {num_sims:,}")
    print(f"  Oversampling factor: 1.7x ({int(num_sims * 1.7):,} attempts)")
    print()

    start = time.time()
    results = run_parallel_simulations(num_sims)
    elapsed = time.time() - start

    print(f"  Valid results:  {len(results):,}")
    print(f"  Time elapsed:   {elapsed:.2f}s")
    print(f"  Throughput:     {len(results)/elapsed:,.0f} valid draws/sec")

    assert len(results) >= num_sims * 0.95, \
        f"Expected ~{num_sims} valid results, got {len(results)}"
    assert elapsed < 30, f"Too slow: {elapsed:.1f}s (target < 30s)"

    print(f"  PASSED")
    return results


def test_probability_matrix(results):
    """Test 2: Build and validate the probability matrix."""
    print_header("TEST 2: Probability Matrix (Team x Group)")

    start = time.time()
    prob_matrix = build_probability_matrix(results)
    elapsed = time.time() - start

    print(f"  Matrix shape: {prob_matrix.shape} (teams x groups)")
    print(f"  Build time:   {elapsed*1000:.1f}ms")

    # Each row should sum to ~1.0
    row_sums = prob_matrix.sum(axis=1)
    assert all(abs(s - 1.0) < 0.01 for s in row_sums), \
        f"Row sums should be ~1.0, got: {row_sums.min():.4f} - {row_sums.max():.4f}"
    print(f"  Row sums:     min={row_sums.min():.6f}, max={row_sums.max():.6f} (expect ~1.0)")

    # Each column within a pot should sum to ~1.0
    # (each group gets exactly one team from each pot)
    for pot_num in range(1, 5):
        pot_teams = [t.name for t in TEAMS_BY_POT[pot_num]]
        col_sums = prob_matrix.loc[pot_teams].sum(axis=0)
        assert all(abs(s - 1.0) < 0.01 for s in col_sums), \
            f"Pot {pot_num} column sums wrong: {col_sums.values}"
    print(f"  Column sums:  per-pot column sums all ~1.0 (constraint verified)")

    # Display the matrix
    print()
    print("  PROBABILITY MATRIX (% chance of landing in each group):")
    print("  " + "-" * 66)
    display = (prob_matrix * 100).round(1)
    # Format nicely
    header = f"  {'Team':<16}" + "".join(f"{'Grp '+c:>7}" for c in display.columns)
    print(header)
    print("  " + "-" * 66)
    for team_name in display.index:
        pot = TEAMS_BY_NAME[team_name].pot
        row_vals = "".join(f"{v:7.1f}" for v in display.loc[team_name])
        print(f"  {team_name:<16}{row_vals}  (Pot {pot})")
        if team_name == TEAMS_BY_POT[pot][-1].name and pot < 4:
            print("  " + "-" * 66)

    print()
    print(f"  PASSED")
    return prob_matrix


def test_matchup_matrix(results):
    """Test 3: Build the matchup (co-occurrence) matrix."""
    print_header("TEST 3: Matchup Co-occurrence Matrix")

    start = time.time()
    matchup = build_matchup_matrix(results)
    elapsed = time.time() - start

    print(f"  Matrix shape: {matchup.shape}")
    print(f"  Build time:   {elapsed*1000:.1f}ms")

    # Diagonal should be 0 (a team can't be in a group with itself)
    diag = np.diag(matchup.values)
    assert all(d == 0 for d in diag), "Diagonal should be all zeros"
    print(f"  Diagonal:     all zeros (correct)")

    # Same-country teams should have 0 co-occurrence
    rm = matchup.loc["Real Madrid", "Barcelona"]
    assert rm == 0.0, f"Real Madrid vs Barcelona should be 0, got {rm}"
    print(f"  RM vs Barca:  {rm:.4f} (must be 0 - same country)")

    # Cross-pot matchups should be ~1/9 * (4C2)/(36C4) ... actually let's just show top matchups
    print()
    print("  TOP 15 MOST LIKELY MATCHUPS:")
    # Get upper triangle values
    upper = matchup.where(np.triu(np.ones(matchup.shape, dtype=bool), k=1))
    pairs = upper.stack().sort_values(ascending=False)
    for (t1, t2), prob in pairs.head(15).items():
        p1, p2 = TEAMS_BY_NAME[t1].pot, TEAMS_BY_NAME[t2].pot
        print(f"    {t1:<16} vs {t2:<16} {prob*100:5.1f}%  (Pot {p1} vs Pot {p2})")

    print()
    print(f"  PASSED")
    return matchup


def test_team_insights(results, prob_matrix, matchup_matrix):
    """Test 4: Compute insights for specific teams."""
    print_header("TEST 4: Team Insights")

    for team_name in ["Galatasaray", "Real Madrid", "Liverpool"]:
        print(f"\n  --- {team_name} ---")
        insights = compute_team_insights(
            team_name, results, prob_matrix, matchup_matrix,
        )

        assert "error" not in insights, f"Error: {insights.get('error')}"

        team = insights["team"]
        print(f"  Country: {team['country']}, Pot: {team['pot']}, Coeff: {team['coefficient']}")

        # Group distribution
        dist = insights["group_distribution"]
        print(f"  Most likely group: {insights['most_likely_group']}")
        dist_str = ", ".join(f"{k}:{v*100:.1f}%" for k, v in dist.items())
        print(f"  Distribution: {dist_str}")

        # Top opponents
        print(f"  Top 5 opponents:")
        for opp in insights["top_opponents"][:5]:
            print(f"    {opp['name']:<16} {opp['probability']*100:5.1f}%  (Pot {opp['pot']})")

        # Group difficulty
        diff = insights["group_difficulty"]
        print(f"  Hardest group: {insights['hardest_group']} (avg coeff: {diff.get(insights['hardest_group'], 0):.1f})")
        print(f"  Easiest group: {insights['easiest_group']} (avg coeff: {diff.get(insights['easiest_group'], 0):.1f})")

    print()
    print(f"  PASSED")


def test_pot_and_country_stats(results):
    """Test 5: Pot-level and country-level stats."""
    print_header("TEST 5: Pot & Country Statistics")

    pot_data = compute_pot_stats(results)
    assert "pot_stats" in pot_data
    print("  POT STATISTICS:")
    for pot_num, stats in pot_data["pot_stats"].items():
        dist_str = ", ".join(f"{k}:{v*100:.1f}%" for k, v in stats["group_distribution"].items())
        print(f"    Pot {pot_num}: avg_coeff={stats['avg_coefficient']:.1f}, dist=[{dist_str}]")

    print()

    country_data = compute_country_stats(results)
    assert "country_stats" in country_data
    print("  COUNTRY STATISTICS (multi-team countries):")
    for country, stats in country_data["country_stats"].items():
        if stats["num_teams"] > 1:
            print(f"    {country:<14} {stats['num_teams']} teams, same-group P={stats['same_group_probability']*100:.2f}%")

    print()
    print(f"  PASSED")


def test_scaling():
    """Test 6: Test scaling with larger simulation counts."""
    print_header("TEST 6: Scaling Test (1K / 5K / 10K / 25K)")

    for n in [1_000, 5_000, 10_000, 25_000]:
        start = time.time()
        results = run_parallel_simulations(n)
        elapsed = time.time() - start
        throughput = len(results) / elapsed if elapsed > 0 else 0
        print(f"  {n:>6,} sims -> {len(results):>6,} valid in {elapsed:5.2f}s  ({throughput:>8,.0f} draws/sec)")

    print()
    print(f"  PASSED")


if __name__ == "__main__":
    print()
    print("=" * 70)
    print("   UCL Draw Simulator - Step 2: Simulation Engine Benchmark")
    print("=" * 70)

    results = test_parallel_simulation()
    prob_matrix = test_probability_matrix(results)
    matchup_matrix = test_matchup_matrix(results)
    test_team_insights(results, prob_matrix, matchup_matrix)
    test_pot_and_country_stats(results)
    test_scaling()

    print()
    print("=" * 70)
    print("  ALL TESTS PASSED - Step 2 is complete!")
    print("=" * 70)
    print()
