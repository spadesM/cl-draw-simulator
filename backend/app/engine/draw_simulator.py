"""
Single draw simulation.

Performs one complete valid UCL draw by:
  1. Iterating through each pot (1-4).
  2. For each team in the pot (shuffled), finding all feasible group placements.
  3. Randomly selecting from feasible groups.
  4. Recording the final assignment.

Uses the constraint engine from constraints.py to ensure every draw is valid.
"""

from __future__ import annotations

import random
from typing import Any

from app.core.teams_data import (
    ALL_TEAMS,
    NUM_GROUPS,
    NUM_POTS,
    TEAMS_BY_POT,
    TEAMS_PER_POT,
    Team,
)
from app.engine.constraints import can_place_in_group


def simulate_single_draw(
    fixed_assignments: dict[str, int] | None = None,
    seed: int | None = None,
) -> dict[str, int] | None:
    """
    Simulate a single valid UCL draw.

    Args:
        fixed_assignments: Pre-determined team→group assignments
            (team_name → group_index 0-8). Used during live draws.
        seed: Optional random seed for reproducibility.

    Returns:
        Dict mapping team_name → group_index (0-8), or None if the draw
        failed (dead-end). With proper constraint checking this should
        be rare, but we handle it gracefully.
    """
    if seed is not None:
        rng = random.Random(seed)
    else:
        rng = random.Random()

    # Initialize 9 empty groups
    groups: list[list[Team]] = [[] for _ in range(NUM_GROUPS)]
    assignment: dict[str, int] = {}

    # Apply fixed assignments first
    if fixed_assignments:
        for team_name, group_idx in fixed_assignments.items():
            team = next((t for t in ALL_TEAMS if t.name == team_name), None)
            if team is None:
                continue
            groups[group_idx].append(team)
            assignment[team_name] = group_idx

    # Draw pot by pot
    for pot_num in range(1, NUM_POTS + 1):
        pot_teams = [t for t in TEAMS_BY_POT[pot_num] if t.name not in assignment]
        rng.shuffle(pot_teams)

        for team in pot_teams:
            current_pot_idx = min(len(g) for g in groups)

            # Find all groups where this team can be placed
            feasible = [
                i for i in range(NUM_GROUPS)
                if can_place_in_group(team, groups[i], current_pot_idx)
            ]

            if not feasible:
                # Dead-end: this draw configuration is invalid
                return None

            # Randomly pick from feasible groups
            chosen_group = rng.choice(feasible)
            groups[chosen_group].append(team)
            assignment[team.name] = chosen_group

    return assignment


def simulate_single_draw_with_groups(
    fixed_assignments: dict[str, int] | None = None,
    seed: int | None = None,
) -> list[list[dict[str, Any]]] | None:
    """
    Like simulate_single_draw but returns the full group structure.

    Returns:
        List of 9 groups, each containing team dicts, or None on failure.
    """
    result = simulate_single_draw(fixed_assignments, seed)
    if result is None:
        return None

    from app.core.teams_data import TEAMS_BY_NAME

    groups: list[list[dict[str, Any]]] = [[] for _ in range(NUM_GROUPS)]
    for team_name, group_idx in result.items():
        team = TEAMS_BY_NAME[team_name]
        groups[group_idx].append(team.to_dict())

    return groups
