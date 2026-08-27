"""
Monte Carlo Simulations API endpoints for the 36-Team UEFA League Phase.
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from app.api.schemas import SimulationMeta, SimulationResponse
from app.core.state import state
from app.engine.simulation import run_full_league_simulation

router = APIRouter(prefix="/simulations", tags=["Simulations"])


class CustomSimulationRequest(BaseModel):
    num_simulations: int = Field(default=500, ge=50, le=10_000)


@router.get("/baseline", response_model=SimulationResponse)
def get_baseline_simulations() -> SimulationResponse:
    """
    Fetch baseline 36x36 matchup matrices (Total, Home, Away) computed via parallel Monte Carlo.
    """
    if not state.is_initialized:
        state.initialize_baseline(500)

    return SimulationResponse(
        meta=SimulationMeta(**state.baseline_meta),
        matchup_matrix=state.baseline_total_matrix.round(6).to_dict(orient="index"),
        home_matchup_matrix=state.baseline_home_matrix.round(6).to_dict(orient="index"),
        away_matchup_matrix=state.baseline_away_matrix.round(6).to_dict(orient="index"),
    )


@router.post("/run", response_model=SimulationResponse)
def run_custom_simulations(request: CustomSimulationRequest) -> SimulationResponse:
    """
    Execute an on-demand batch of parallel Monte Carlo simulations for 36 teams and 144 matches.
    """
    result = run_full_league_simulation(num_simulations=request.num_simulations)

    return SimulationResponse(
        meta=SimulationMeta(**result["meta"]),
        matchup_matrix=result["matchup_matrix"],
        home_matchup_matrix=result["home_matchup_matrix"],
        away_matchup_matrix=result["away_matchup_matrix"],
    )
