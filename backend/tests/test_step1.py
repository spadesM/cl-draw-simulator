"""
Step 1 Validation Script.

Tests:
1. Team data integrity (36 teams, 4 pots of 9, country mapping).
2. Constraint validation (same-country, incompatible, cold countries).
3. Single draw simulation produces valid results.
4. Quick batch (100 draws) to verify constraint compliance.
"""

import sys
import os
import time
import io

# Force UTF-8 output on Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.core.teams_data import (
    ALL_TEAMS,
    COLD_COUNTRIES,
    INCOMPATIBLE_COUNTRIES,
    NUM_GROUPS,
    NUM_POTS,
    TEAMS_BY_COUNTRY,
    TEAMS_BY_NAME,
    TEAMS_BY_POT,
    TEAMS_PER_POT,
    get_all_countries,
)
from app.engine.constraints import (
    can_place_in_group,
    cold_country_violation,
    incompatible_country_violation,
    same_country_violation,
)
from app.engine.draw_simulator import simulate_single_draw


def test_team_data():
    """Test that team data is correctly structured."""
    print("=" * 60)
    print("TEST 1: Team Data Integrity")
    print("=" * 60)

    assert len(ALL_TEAMS) == 36, f"Expected 36 teams, got {len(ALL_TEAMS)}"
    print(f"  [OK] Total teams: {len(ALL_TEAMS)}")

    for pot_num in range(1, NUM_POTS + 1):
        pot_teams = TEAMS_BY_POT[pot_num]
        assert len(pot_teams) == TEAMS_PER_POT, \
            f"Pot {pot_num} has {len(pot_teams)} teams, expected {TEAMS_PER_POT}"
        print(f"  [OK] Pot {pot_num}: {len(pot_teams)} teams - {[t.name for t in pot_teams]}")

    countries = get_all_countries()
    print(f"  [OK] Countries represented: {len(countries)} -> {countries}")

    # Check specific teams exist
    for name in ["Galatasaray", "Real Madrid", "Bayern", "Liverpool"]:
        assert name in TEAMS_BY_NAME, f"Team '{name}' not found"
    print(f"  [OK] Key teams verified (Galatasaray, Real Madrid, Bayern, etc.)")

    print("  PASSED\n")


def test_constraints():
    """Test constraint functions."""
    print("=" * 60)
    print("TEST 2: Constraint Validation")
    print("=" * 60)

    # Same country
    rm = TEAMS_BY_NAME["Real Madrid"]
    barca = TEAMS_BY_NAME["Barcelona"]
    bayern = TEAMS_BY_NAME["Bayern"]

    assert same_country_violation(barca, [rm]) == True, \
        "Barcelona & Real Madrid should violate same-country"
    assert same_country_violation(bayern, [rm]) == False, \
        "Bayern & Real Madrid should NOT violate same-country"
    print("  [OK] Same-country constraint works")

    # Incompatible countries
    shakhtar = TEAMS_BY_NAME["Shakhtar"]  # Ukraine
    assert "Russia" in INCOMPATIBLE_COUNTRIES.get("Ukraine", set()), \
        "Ukraine should be incompatible with Russia"
    print("  [OK] Incompatible countries (Ukraine/Russia) verified")

    # Cold countries
    bodo = TEAMS_BY_NAME["Bodø/Glimt"]  # Norway
    viking = TEAMS_BY_NAME["Viking"]  # Norway
    assert bodo.country in COLD_COUNTRIES, "Norway should be cold"

    from app.core.teams_data import Team
    fake_cold_1 = Team("FakeTeam1", "Finland", 1, 10.0)
    fake_cold_2 = Team("FakeTeam2", "Sweden", 1, 10.0)
    assert cold_country_violation(bodo, [fake_cold_1, fake_cold_2]) == True, \
        "3 cold teams should violate"
    print("  [OK] Cold country constraint works")

    # can_place_in_group
    assert can_place_in_group(rm, [], 0) == True, \
        "Should be able to place in empty group"
    assert can_place_in_group(barca, [rm], 1) == False, \
        "Should NOT place Barcelona with Real Madrid (same country)"
    assert can_place_in_group(bayern, [rm], 1) == True, \
        "Should be able to place Bayern with Real Madrid"
    print("  [OK] can_place_in_group works correctly")

    print("  PASSED\n")


def test_single_draw():
    """Test that a single draw produces a valid result."""
    print("=" * 60)
    print("TEST 3: Single Draw Simulation")
    print("=" * 60)

    result = simulate_single_draw(seed=42)
    assert result is not None, "Draw should not fail with a valid seed"
    assert len(result) == 36, f"Expected 36 assignments, got {len(result)}"
    print(f"  [OK] Draw completed with {len(result)} team assignments")

    # Verify constraints
    groups: dict[int, list[str]] = {}
    for team_name, group_idx in result.items():
        groups.setdefault(group_idx, []).append(team_name)

    # Check group sizes (should be exactly 4 teams per group)
    for gi in range(NUM_GROUPS):
        team_names = groups.get(gi, [])
        assert len(team_names) == NUM_POTS, \
            f"Group {chr(ord('A') + gi)} has {len(team_names)} teams, expected {NUM_POTS}"

    print(f"  [OK] All 9 groups have exactly 4 teams each")

    # Check one team per pot per group
    for gi in range(NUM_GROUPS):
        team_names = groups[gi]
        pots_in_group = [TEAMS_BY_NAME[tn].pot for tn in team_names]
        assert sorted(pots_in_group) == [1, 2, 3, 4], \
            f"Group {chr(ord('A') + gi)} pot distribution wrong: {pots_in_group}"
    print(f"  [OK] Each group has one team from each pot")

    # Check no same-country in any group
    for gi in range(NUM_GROUPS):
        team_names = groups[gi]
        countries = [TEAMS_BY_NAME[tn].country for tn in team_names]
        assert len(countries) == len(set(countries)), \
            f"Group {chr(ord('A') + gi)} has same-country conflict: {countries}"
    print(f"  [OK] No same-country violations in any group")

    # Print the draw
    print(f"\n  Sample Draw (seed=42):")
    for gi in range(NUM_GROUPS):
        label = chr(ord('A') + gi)
        team_names = groups[gi]
        teams_str = ", ".join(
            f"{tn} ({TEAMS_BY_NAME[tn].country})" for tn in team_names
        )
        print(f"     Group {label}: {teams_str}")

    print("\n  PASSED\n")


def test_batch_draws():
    """Test a batch of draws for consistent validity."""
    print("=" * 60)
    print("TEST 4: Batch Draw Validation (100 draws)")
    print("=" * 60)

    valid = 0
    invalid = 0
    constraint_violations = 0
    start = time.time()

    for seed in range(100):
        result = simulate_single_draw(seed=seed * 7919)
        if result is None:
            invalid += 1
            continue

        valid += 1

        # Validate constraints
        groups: dict[int, list[str]] = {}
        for team_name, group_idx in result.items():
            groups.setdefault(group_idx, []).append(team_name)

        for gi in range(NUM_GROUPS):
            team_names = groups.get(gi, [])
            countries = [TEAMS_BY_NAME[tn].country for tn in team_names]
            if len(countries) != len(set(countries)):
                constraint_violations += 1
                print(f"  WARNING: Violation in seed {seed}: Group {gi} same-country: {countries}")

    elapsed = time.time() - start

    print(f"  [OK] Valid draws: {valid}/{valid + invalid} ({valid/(valid+invalid)*100:.1f}%)")
    print(f"  [OK] Constraint violations found: {constraint_violations}")
    print(f"  [OK] Time: {elapsed:.3f}s ({elapsed/100*1000:.1f}ms per draw)")

    assert valid > 50, f"Too many invalid draws: {invalid}/100"
    assert constraint_violations == 0, f"Found {constraint_violations} constraint violations!"

    print("  PASSED\n")


if __name__ == "__main__":
    print()
    print("=" * 60)
    print("   UCL Draw Simulator - Step 1 Validation Tests")
    print("=" * 60)
    print()

    test_team_data()
    test_constraints()
    test_single_draw()
    test_batch_draws()

    print("=" * 60)
    print("ALL TESTS PASSED - Step 1 is complete!")
    print("=" * 60)
