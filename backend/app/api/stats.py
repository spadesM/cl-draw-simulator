"""
Statistics & Deep Team Insights API endpoints for the 36-Team UEFA League Phase.
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from app.api.schemas import (
    OpponentOdds,
    ScheduleDifficulty,
    TeamInsightsResponse,
    TeamSchema,
)
from app.core.state import state
from app.core.teams_data import TEAMS_BY_NAME

router = APIRouter(prefix="/stats", tags=["Statistics & Insights"])


@router.get("/teams/{team_name}", response_model=TeamInsightsResponse)
def get_team_insights_endpoint(
    team_name: str,
    live: bool = Query(default=False, description="Use live state instead of baseline"),
) -> TeamInsightsResponse:
    """
    Fetch deep analytical fixture predictions for a specific requested team:
      - 8 Opponent probabilities grouped by Pot (Pot 1, Pot 2, Pot 3, Pot 4).
      - Home vs Away allocation odds per opponent.
      - Expected schedule difficulty score (Sum of 8 opponents' UEFA coefficients).
      - Easiest and hardest potential fixture combinations.
    """
    if not state.is_initialized:
        state.initialize_baseline(500)

    team = TEAMS_BY_NAME.get(team_name)
    if team is None:
        raise HTTPException(
            status_code=404,
            detail=f"Team '{team_name}' not found.",
        )

    insights = state.get_team_insights(team_name=team_name, live=live)
    if "error" in insights:
        raise HTTPException(status_code=500, detail=insights["error"])

    formatted_pots: dict[str, list[OpponentOdds]] = {}
    for pot_key, opp_list in insights["opponents_by_pot"].items():
        formatted_pots[pot_key] = [OpponentOdds(**o) for o in opp_list]

    return TeamInsightsResponse(
        team=TeamSchema(**insights["team"]),
        total_simulations=insights["total_simulations"],
        opponents_by_pot=formatted_pots,
        schedule_difficulty=ScheduleDifficulty(**insights["schedule_difficulty"]),
    )
