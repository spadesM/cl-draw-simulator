"""
Teams & Metadata API endpoints for 36-Team League Phase.
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.api.schemas import TeamSchema, TeamsDataResponse
from app.core.teams_data import (
    ALL_TEAMS,
    COLD_COUNTRIES,
    INCOMPATIBLE_COUNTRY_PAIRS,
    NUM_POTS,
    TEAMS_BY_NAME,
    TEAMS_BY_POT,
    TEAMS_PER_POT,
    get_all_countries,
)

router = APIRouter(prefix="/teams", tags=["Teams"])


@router.get("", response_model=TeamsDataResponse)
def get_all_teams_data() -> TeamsDataResponse:
    """Return all 36 teams grouped by pots, plus countries and UEFA constraint rules."""
    pots_data: dict[int, list[TeamSchema]] = {}
    for pot_num in range(1, NUM_POTS + 1):
        pots_data[pot_num] = [
            TeamSchema(
                name=t.name,
                country=t.country,
                pot=t.pot,
                coefficient=t.coefficient,
            )
            for t in TEAMS_BY_POT[pot_num]
        ]

    teams_list = [
        TeamSchema(
            name=t.name,
            country=t.country,
            pot=t.pot,
            coefficient=t.coefficient,
        )
        for t in ALL_TEAMS
    ]

    return TeamsDataResponse(
        total_teams=len(ALL_TEAMS),
        num_pots=NUM_POTS,
        teams_per_pot=TEAMS_PER_POT,
        total_matches=144,
        pots=pots_data,
        teams=teams_list,
        countries=get_all_countries(),
        incompatible_pairs=INCOMPATIBLE_COUNTRY_PAIRS,
        cold_countries=sorted(COLD_COUNTRIES),
    )


@router.get("/{team_name}", response_model=TeamSchema)
def get_single_team(team_name: str) -> TeamSchema:
    """Fetch metadata for a single team by exact name."""
    team = TEAMS_BY_NAME.get(team_name)
    if team is None:
        raise HTTPException(
            status_code=404,
            detail=f"Team '{team_name}' not found.",
        )
    return TeamSchema(
        name=team.name,
        country=team.country,
        pot=team.pot,
        coefficient=team.coefficient,
    )
