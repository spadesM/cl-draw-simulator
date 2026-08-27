"""
Draw constraint validation engine.

Ported from the inker/draw TypeScript codebase:
  - engine/predicates/uefa/gs/index.ts   (main predicate)
  - engine/dfs/gs.ts                     (DFS feasibility check)
  - utils/backtrack.ts                   (backtracking with restarts)

This module implements the GROUP STAGE draw format but adapted for the
new UCL league-phase: 36 teams in 4 pots of 9. Each team is drawn into
one of 9 "group positions" (A-I). The constraints are:

  1. SAME-COUNTRY PROTECTION:
     No two teams from the same country can share a group position.

  2. INCOMPATIBLE COUNTRIES:
     Certain country pairs (e.g. Russia/Ukraine) cannot share a group.

  3. COLD COUNTRY LIMIT:
     At most 2 teams from "cold" countries per group (scheduling constraint).

  4. DEAD-END PREVENTION (feasibility):
     Before placing a team, a DFS check verifies that all remaining
     undrawn teams can still be placed without violating constraints.
     This prevents dead-end draws.
"""

from __future__ import annotations

import random
from typing import Sequence

from app.core.teams_data import (
    COLD_COUNTRIES,
    INCOMPATIBLE_COUNTRIES,
    NUM_GROUPS,
    NUM_POTS,
    Team,
    TEAMS_PER_POT,
)


# --------------------------------------------------------------------------- #
#  Constraint checks
# --------------------------------------------------------------------------- #

def same_country_violation(team: Team, group: list[Team]) -> bool:
    """True if placing `team` in `group` creates a same-country conflict."""
    return any(t.country == team.country for t in group)


def incompatible_country_violation(team: Team, group: list[Team]) -> bool:
    """True if placing `team` in `group` creates an incompatible-country conflict."""
    conflicts = INCOMPATIBLE_COUNTRIES.get(team.country)
    if conflicts is None:
        return False
    return any(t.country in conflicts for t in group)


def cold_country_violation(team: Team, group: list[Team], max_cold: int = 2) -> bool:
    """True if placing `team` would exceed the cold-country limit."""
    if team.country not in COLD_COUNTRIES:
        return False
    cold_count = sum(1 for t in group if t.country in COLD_COUNTRIES)
    return cold_count >= max_cold


def can_place_in_group(team: Team, group: list[Team], current_pot_index: int) -> bool:
    """
    Check if `team` can be placed in `group` without violating any constraint.

    Corresponds to the predicate in engine/predicates/uefa/gs/index.ts:
      - group.length > currentPotIndex  → group is full for this pot level
      - group.some(isFromCountryOf(picked))  → same-country violation
      - group.some(isCountryIncompatibleWith(picked))  → incompatible countries
      - !isMaxTwoColdTeams([...group, picked])  → cold country limit
    """
    # Group already has a team from this pot level
    if len(group) > current_pot_index:
        return False

    if same_country_violation(team, group):
        return False

    if incompatible_country_violation(team, group):
        return False

    if cold_country_violation(team, group):
        return False

    return True


# --------------------------------------------------------------------------- #
#  Dead-end prevention via DFS feasibility check
#  Ported from engine/dfs/gs.ts → anyGroupPossible + utils/backtrack.ts
# --------------------------------------------------------------------------- #

class _BudgetExhausted(Exception):
    """Raised when the DFS node budget is exceeded."""
    pass


def _search_with_budget(
    remaining_teams: list[Team],
    groups: list[list[Team]],
    num_groups: int,
    depth: int,
    budget: list[int],  # mutable single-element list for pass-by-ref
) -> bool:
    """
    Recursive DFS with mutable state and budget.
    Ported from backtrack.ts → searchWithBudget.
    """
    n = len(remaining_teams)
    if depth >= n:
        return True  # All teams placed

    budget[0] -= 1
    if budget[0] < 0:
        raise _BudgetExhausted()

    team = remaining_teams[depth]
    current_pot_idx = min(len(g) for g in groups)

    # Build candidate list (shuffle for randomised restarts)
    candidates = [
        i for i in range(num_groups)
        if can_place_in_group(team, groups[i], current_pot_idx)
    ]
    random.shuffle(candidates)

    for gi in candidates:
        groups[gi].append(team)
        try:
            if _search_with_budget(remaining_teams, groups, num_groups, depth + 1, budget):
                groups[gi].pop()
                return True
        except _BudgetExhausted:
            groups[gi].pop()
            raise
        groups[gi].pop()

    return False


def _dfs_feasible(
    remaining_teams: list[Team],
    groups: list[list[Team]],
    num_groups: int,
    initial_budget: int = 10_000,
) -> bool:
    """
    Check that all `remaining_teams` can still be placed into `groups`
    without violating constraints.

    Uses recursive DFS with restart-doubling (ported from backtrack.ts's
    findFirstSolutionMutable). Heavy-tailed runtimes are handled by
    restarting with a doubled node budget each time.
    """
    if not remaining_teams:
        return True

    node_budget = initial_budget
    while True:
        budget = [node_budget]
        try:
            result = _search_with_budget(
                remaining_teams, groups, num_groups, 0, budget,
            )
            return result  # Definitive answer (True or False)
        except _BudgetExhausted:
            node_budget *= 2  # Restart with doubled budget


def get_feasible_groups(
    team: Team,
    groups: list[list[Team]],
    remaining_in_pots: list[list[Team]],
) -> list[int]:
    """
    Return the list of group indices where `team` can be feasibly placed.

    For each candidate group, we:
      1. Check basic constraint satisfaction.
      2. Tentatively place the team.
      3. Run a DFS feasibility check on remaining teams.
      4. Undo the tentative placement.

    This is the equivalent of allPossibleGroups() in engine/dfs/gs.ts.
    """
    current_pot_idx = min(len(g) for g in groups)
    num_groups = len(groups)
    feasible_indices: list[int] = []

    # Collect remaining teams (flat list from remaining pots)
    remaining = []
    for pot_teams in remaining_in_pots:
        remaining.extend(pot_teams)

    for gi in range(num_groups):
        if not can_place_in_group(team, groups[gi], current_pot_idx):
            continue

        # Tentatively place
        groups[gi].append(team)

        # Deep-copy groups for feasibility check
        groups_copy = [g[:] for g in groups]
        if _dfs_feasible(remaining, groups_copy, num_groups):
            feasible_indices.append(gi)

        # Undo
        groups[gi].pop()

    return feasible_indices
