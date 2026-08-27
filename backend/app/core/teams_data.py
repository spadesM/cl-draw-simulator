"""
UCL 2025-26 Champions League League Stage - Teams & Pots Dataset.

Based on the inker/draw repository's cl/ls/2026/pots.json data.
36 teams across 4 pots of 9 teams each.
Each team plays 8 matches (2 per pot - one home, one away).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Team:
    """A team participating in the UCL draw."""
    name: str
    country: str
    pot: int          # 1-indexed pot number
    coefficient: float  # Mock UEFA coefficient for analytics

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "country": self.country,
            "pot": self.pot,
            "coefficient": self.coefficient,
        }


# --------------------------------------------------------------------------- #
#  Incompatible country pairs (cannot be drawn together in the same group /
#  cannot face each other). Ported from:
#  engine/predicates/uefa/utils/incompatibleCountries/constraints.ts
# --------------------------------------------------------------------------- #
INCOMPATIBLE_COUNTRY_PAIRS: list[tuple[str, str]] = [
    ("Russia", "Ukraine"),
    ("Azerbaijan", "Armenia"),
    ("Serbia", "Kosovo"),
    ("Bosnia & Herzegovina", "Kosovo"),
    ("Spain", "Gibraltar"),
]


def build_incompatible_map() -> dict[str, set[str]]:
    """Build a bidirectional lookup of incompatible countries."""
    m: dict[str, set[str]] = {}
    for a, b in INCOMPATIBLE_COUNTRY_PAIRS:
        m.setdefault(a, set()).add(b)
        m.setdefault(b, set()).add(a)
    return m


INCOMPATIBLE_COUNTRIES: dict[str, set[str]] = build_incompatible_map()

# --------------------------------------------------------------------------- #
#  Cold countries – at most N cold teams per group so that scheduling
#  matchdays with home games in winter is feasible.
#  Ported from: engine/predicates/uefa/utils/coldCountries/index.ts
# --------------------------------------------------------------------------- #
COLD_COUNTRIES: frozenset[str] = frozenset([
    "Belarus", "Estonia", "Faroe Islands", "Finland", "Iceland",
    "Kazakhstan", "Latvia", "Lithuania", "Norway", "Russia", "Sweden",
])


# --------------------------------------------------------------------------- #
#  Team data – UCL 2025-26 League Phase (from cl/ls/2026/pots.json)
#  Coefficients are mock values for analytics (higher = stronger).
# --------------------------------------------------------------------------- #

_RAW_POTS: list[list[dict[str, Any]]] = [
    # Pot 1
    [
        {"name": "Paris SG",      "country": "France",      "coefficient": 116.0},
        {"name": "Bayern",        "country": "Germany",     "coefficient": 138.0},
        {"name": "Real Madrid",   "country": "Spain",       "coefficient": 136.0},
        {"name": "Liverpool",     "country": "England",     "coefficient": 107.0},
        {"name": "Internazionale","country": "Italy",       "coefficient": 101.0},
        {"name": "Man City",      "country": "England",     "coefficient": 148.0},
        {"name": "Arsenal",       "country": "England",     "coefficient": 96.0},
        {"name": "Barcelona",     "country": "Spain",       "coefficient": 114.0},
        {"name": "Atlético",      "country": "Spain",       "coefficient": 109.0},
    ],
    # Pot 2
    [
        {"name": "Dortmund",      "country": "Germany",     "coefficient": 97.0},
        {"name": "Roma",          "country": "Italy",       "coefficient": 79.0},
        {"name": "Sporting CP",   "country": "Portugal",    "coefficient": 73.0},
        {"name": "Aston Villa",   "country": "England",     "coefficient": 64.0},
        {"name": "Porto",         "country": "Portugal",    "coefficient": 79.0},
        {"name": "Man United",    "country": "England",     "coefficient": 82.0},
        {"name": "Club Brugge",   "country": "Belgium",     "coefficient": 54.0},
        {"name": "Betis",         "country": "Spain",       "coefficient": 62.0},
        {"name": "PSV",           "country": "Netherlands", "coefficient": 56.0},
    ],
    # Pot 3
    [
        {"name": "Feyenoord",     "country": "Netherlands", "coefficient": 57.0},
        {"name": "Lille",         "country": "France",      "coefficient": 51.0},
        {"name": "Bodø/Glimt",    "country": "Norway",      "coefficient": 33.0},
        {"name": "Napoli",        "country": "Italy",       "coefficient": 72.0},
        {"name": "Leipzig",       "country": "Germany",     "coefficient": 72.0},
        {"name": "Villarreal",    "country": "Spain",       "coefficient": 69.0},
        {"name": "Fenerbahçe",    "country": "Türkiye",     "coefficient": 43.0},
        {"name": "Shakhtar",      "country": "Ukraine",     "coefficient": 56.0},
        {"name": "Galatasaray",   "country": "Türkiye",     "coefficient": 51.0},
    ],
    # Pot 4
    [
        {"name": "Slavia",        "country": "Czechia",     "coefficient": 26.0},
        {"name": "Slovan",        "country": "Slovakia",    "coefficient": 14.0},
        {"name": "Stuttgart",     "country": "Germany",     "coefficient": 45.0},
        {"name": "AEK",           "country": "Greece",      "coefficient": 19.0},
        {"name": "LASK",          "country": "Austria",     "coefficient": 21.0},
        {"name": "Como",          "country": "Italy",       "coefficient": 20.0},
        {"name": "Lens",          "country": "France",      "coefficient": 36.0},
        {"name": "Viking",        "country": "Norway",      "coefficient": 12.0},
        {"name": "Sabah",         "country": "Azerbaijan",  "coefficient": 10.0},
    ],
]


def build_teams() -> list[Team]:
    """Build the flat list of all 36 teams with pot assignments."""
    teams: list[Team] = []
    for pot_idx, pot in enumerate(_RAW_POTS):
        for entry in pot:
            teams.append(Team(
                name=entry["name"],
                country=entry["country"],
                pot=pot_idx + 1,
                coefficient=entry["coefficient"],
            ))
    return teams


# Pre-built lookups
ALL_TEAMS: list[Team] = build_teams()
TEAMS_BY_NAME: dict[str, Team] = {t.name: t for t in ALL_TEAMS}
TEAMS_BY_POT: dict[int, list[Team]] = {}
TEAMS_BY_COUNTRY: dict[str, list[Team]] = {}

for _t in ALL_TEAMS:
    TEAMS_BY_POT.setdefault(_t.pot, []).append(_t)
    TEAMS_BY_COUNTRY.setdefault(_t.country, []).append(_t)

NUM_POTS = 4
TEAMS_PER_POT = 9
NUM_GROUPS = 9           # 9 "positions" in the league table context
GROUP_SIZE = NUM_POTS     # Each group has exactly one team from each pot


def get_all_countries() -> list[str]:
    """Return sorted list of unique countries."""
    return sorted(set(t.country for t in ALL_TEAMS))
