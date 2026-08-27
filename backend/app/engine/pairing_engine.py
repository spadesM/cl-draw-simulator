"""
UEFA Champions League 36-Team League Stage Pairing & Constraint Solver.

Ported from inker/draw:
  src/engine/dfs/ls/generatePairings/getFirstSuitableMatch.ts

Rules:
  - 36 teams in 4 pots of 9 (Pots 1-4, 0-indexed 0-3).
  - Each team plays 8 matches: 2 opponents from each of the 4 pots (1 Home, 1 Away).
  - 144 matches total in tournament.
  - Country protection: no same-country matches.
  - Max 2 opponents from any other single country.
  - Geopolitical exclusions (Russia/Ukraine, etc.).
  - No rematches.
"""

from __future__ import annotations

import random
from typing import Any

from app.core.teams_data import (
    ALL_TEAMS,
    INCOMPATIBLE_COUNTRIES,
    NUM_POTS,
    TEAMS_PER_POT,
    Team,
)


def home_bit(pot: int) -> int:
    return 1 << (pot * 2)


def away_bit(pot: int) -> int:
    return 1 << (pot * 2 + 1)


class LeagueStageSolver:
    """
    Ultra-fast bitmask DFS solver for the 36-team UEFA League Phase.
    Uses native flat integer lists for maximal Python loop throughput.
    """

    def __init__(self, teams: list[Team] | None = None) -> None:
        if teams is None:
            teams = ALL_TEAMS

        self.teams = teams
        self.num_teams = len(teams)
        self.num_pots = NUM_POTS
        self.num_teams_per_pot = TEAMS_PER_POT
        self.max_home_per_team = self.num_pots  # 4
        self.max_matches_per_pot_pair = self.num_teams_per_pot  # 9

        # Country mapping to integer IDs
        self.country_to_id: dict[str, int] = {}
        for t in self.teams:
            if t.country not in self.country_to_id:
                self.country_to_id[t.country] = len(self.country_to_id)
        self.num_countries = len(self.country_to_id)

        self.country_by_team: list[int] = [self.country_to_id[t.country] for t in self.teams]
        self.pot_by_team: list[int] = [t.pot - 1 for t in self.teams]

        # Incompatibility table: list of sets
        self.incompatible_sets: list[set[int]] = [set() for _ in range(self.num_teams)]
        for i, t1 in enumerate(self.teams):
            incomp_set = INCOMPATIBLE_COUNTRIES.get(t1.country, set())
            for j, t2 in enumerate(self.teams):
                if i == j or t1.country == t2.country or t2.country in incomp_set:
                    self.incompatible_sets[i].add(j)

        # Precompute candidate lists per pot pair
        # candidates[hp][ap] = list of (h, a) valid match pairs
        self.candidates_by_pot_pair: list[list[list[tuple[int, int]]]] = [
            [[] for _ in range(self.num_pots)] for _ in range(self.num_pots)
        ]
        for hp in range(self.num_pots):
            h_start = hp * self.num_teams_per_pot
            for ap in range(self.num_pots):
                a_start = ap * self.num_teams_per_pot
                for h in range(h_start, h_start + self.num_teams_per_pot):
                    for a in range(a_start, a_start + self.num_teams_per_pot):
                        if a not in self.incompatible_sets[h]:
                            self.candidates_by_pot_pair[hp][ap].append((h, a))

    def solve_full_draw(
        self,
        allocated_matches: list[tuple[int, int]] | None = None,
        seed: int | None = None,
    ) -> list[tuple[int, int]] | None:
        """
        Generate all 144 tournament match pairings.
        Returns list of (h, a) where h is home team index, a is away team index.
        """
        rng = random.Random(seed)

        num_games_by_pot_pair = [0] * (self.num_pots * self.num_pots)
        num_home_games_by_team = [0] * self.num_teams
        num_away_games_by_team = [0] * self.num_teams
        num_home_opponents_from_country = [0] * (self.num_teams * self.num_countries)
        num_away_opponents_from_country = [0] * (self.num_teams * self.num_countries)
        played_with_pot_mask = [0] * self.num_teams
        has_played_pair = [0] * (self.num_teams * self.num_teams)

        allocated_matches_list: list[tuple[int, int]] = []
        allocated_count = [0]

        def apply_match(h: int, a: int) -> None:
            hp = self.pot_by_team[h]
            ap = self.pot_by_team[a]
            h_country = self.country_by_team[h]
            a_country = self.country_by_team[a]

            num_games_by_pot_pair[hp * self.num_pots + ap] += 1
            num_home_games_by_team[h] += 1
            num_away_games_by_team[a] += 1
            num_home_opponents_from_country[h * self.num_countries + a_country] += 1
            num_away_opponents_from_country[a * self.num_countries + h_country] += 1
            played_with_pot_mask[h] |= home_bit(ap)
            played_with_pot_mask[a] |= away_bit(hp)
            has_played_pair[h * self.num_teams + a] = 1
            has_played_pair[a * self.num_teams + h] = 1
            allocated_matches_list.append((h, a))
            allocated_count[0] += 1

        def undo_match(h: int, a: int) -> None:
            hp = self.pot_by_team[h]
            ap = self.pot_by_team[a]
            h_country = self.country_by_team[h]
            a_country = self.country_by_team[a]

            num_games_by_pot_pair[hp * self.num_pots + ap] -= 1
            num_home_games_by_team[h] -= 1
            num_away_games_by_team[a] -= 1
            num_home_opponents_from_country[h * self.num_countries + a_country] -= 1
            num_away_opponents_from_country[a * self.num_countries + h_country] -= 1
            played_with_pot_mask[h] ^= home_bit(ap)
            played_with_pot_mask[a] ^= away_bit(hp)
            has_played_pair[h * self.num_teams + a] = 0
            has_played_pair[a * self.num_teams + h] = 0
            allocated_matches_list.pop()
            allocated_count[0] -= 1

        def can_play(h: int, a: int) -> bool:
            if num_home_games_by_team[h] >= self.max_home_per_team:
                return False
            if num_away_games_by_team[a] >= self.max_home_per_team:
                return False

            hp = self.pot_by_team[h]
            ap = self.pot_by_team[a]

            if num_games_by_pot_pair[hp * self.num_pots + ap] >= self.max_matches_per_pot_pair:
                return False

            if (played_with_pot_mask[h] & home_bit(ap)) != 0:
                return False
            if (played_with_pot_mask[a] & away_bit(hp)) != 0:
                return False

            if has_played_pair[h * self.num_teams + a] != 0:
                return False

            h_country = self.country_by_team[h]
            a_country = self.country_by_team[a]

            if h_country == a_country:
                return False

            if a in self.incompatible_sets[h]:
                return False

            # Max 2 opponents from any single country
            h_opp_count = (
                num_home_opponents_from_country[h * self.num_countries + a_country]
                + num_away_opponents_from_country[h * self.num_countries + a_country]
            )
            if h_opp_count >= 2:
                return False

            a_opp_count = (
                num_home_opponents_from_country[a * self.num_countries + h_country]
                + num_away_opponents_from_country[a * self.num_countries + h_country]
            )
            if a_opp_count >= 2:
                return False

            return True

        if allocated_matches:
            for h, a in allocated_matches:
                if not can_play(h, a):
                    return None
                apply_match(h, a)

        # Lookahead Pruning
        def has_undersupplied_block() -> bool:
            for hp in range(self.num_pots):
                for ap in range(self.num_pots):
                    needed = self.max_matches_per_pot_pair - num_games_by_pot_pair[hp * self.num_pots + ap]
                    if needed <= 0:
                        continue

                    # Eligible home teams in hp
                    eligible_h = 0
                    start_h = hp * self.num_teams_per_pot
                    h_bit = home_bit(ap)
                    for h in range(start_h, start_h + self.num_teams_per_pot):
                        if (played_with_pot_mask[h] & h_bit) == 0:
                            eligible_h += 1
                    if eligible_h < needed:
                        return True

                    # Eligible away teams in ap
                    eligible_a = 0
                    start_a = ap * self.num_teams_per_pot
                    a_bit = away_bit(hp)
                    for a in range(start_a, start_a + self.num_teams_per_pot):
                        if (played_with_pot_mask[a] & a_bit) == 0:
                            eligible_a += 1
                    if eligible_a < needed:
                        return True

            return False

        def has_uncoverable_slot() -> bool:
            for team in range(self.num_teams):
                for pot in range(self.num_pots):
                    if (played_with_pot_mask[team] & home_bit(pot)) == 0:
                        found = False
                        start_a = pot * self.num_teams_per_pot
                        for a in range(start_a, start_a + self.num_teams_per_pot):
                            if can_play(team, a):
                                found = True
                                break
                        if not found:
                            return True

                    if (played_with_pot_mask[team] & away_bit(pot)) == 0:
                        found = False
                        start_h = pot * self.num_teams_per_pot
                        for h in range(start_h, start_h + self.num_teams_per_pot):
                            if can_play(h, team):
                                found = True
                                break
                        if not found:
                            return True
            return False

        # DFS Backtracking with iterative restarts
        total_matches = 144
        node_budget = [20_000]

        def search() -> bool:
            if allocated_count[0] == total_matches:
                return True

            node_budget[0] -= 1
            if node_budget[0] <= 0:
                return False

            if has_undersupplied_block() or has_uncoverable_slot():
                return False

            # Find pot pair with least remaining slots (> 0)
            best_hp, best_ap = -1, -1
            min_rem = 999
            for hp in range(self.num_pots):
                for ap in range(self.num_pots):
                    rem = self.max_matches_per_pot_pair - num_games_by_pot_pair[hp * self.num_pots + ap]
                    if 0 < rem < min_rem:
                        min_rem = rem
                        best_hp = hp
                        best_ap = ap

            if best_hp == -1:
                return False

            # Pick most constrained home team in best_hp
            start_h = best_hp * self.num_teams_per_pot
            h_bit = home_bit(best_ap)
            h_candidates = [
                h for h in range(start_h, start_h + self.num_teams_per_pot)
                if (played_with_pot_mask[h] & h_bit) == 0
            ]
            if not h_candidates:
                return False

            rng.shuffle(h_candidates)
            chosen_h = h_candidates[0]

            # Find all legal away teams in best_ap
            start_a = best_ap * self.num_teams_per_pot
            a_candidates = [
                a for a in range(start_a, start_a + self.num_teams_per_pot)
                if can_play(chosen_h, a)
            ]
            if not a_candidates:
                return False

            rng.shuffle(a_candidates)

            for chosen_a in a_candidates:
                apply_match(chosen_h, chosen_a)
                if search():
                    return True
                undo_match(chosen_h, chosen_a)

            return False

        for restart in range(5):
            node_budget = [20_000 * (restart + 1)]
            if search():
                return list(allocated_matches_list)

        return None

    def get_opponents_for_team(
        self,
        full_matches: list[tuple[int, int]],
        team_idx: int,
    ) -> dict[str, list[dict[str, Any]]]:
        """
        Group the 8 matches for team_idx by Pot (Pots 1-4) with Home/Away designation.
        """
        pots_opponents: dict[str, list[dict[str, Any]]] = {
            f"Pot {p}": [] for p in range(1, self.num_pots + 1)
        }

        for h, a in full_matches:
            if h == team_idx:
                opp_team = self.teams[a]
                pot_key = f"Pot {opp_team.pot}"
                pots_opponents[pot_key].append({
                    "name": opp_team.name,
                    "country": opp_team.country,
                    "pot": opp_team.pot,
                    "coefficient": opp_team.coefficient,
                    "location": "Home",
                })
            elif a == team_idx:
                opp_team = self.teams[h]
                pot_key = f"Pot {opp_team.pot}"
                pots_opponents[pot_key].append({
                    "name": opp_team.name,
                    "country": opp_team.country,
                    "pot": opp_team.pot,
                    "coefficient": opp_team.coefficient,
                    "location": "Away",
                })

        return pots_opponents


solver = LeagueStageSolver()
