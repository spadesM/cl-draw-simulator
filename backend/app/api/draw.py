"""
Live Draw Controller API endpoints for the 36-Team UEFA League Phase.
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.api.schemas import LiveDrawStateResponse, LiveDrawTeamRequest
from app.api.ws import manager
from app.core.state import state
from app.core.teams_data import TEAMS_BY_NAME

router = APIRouter(prefix="/draw", tags=["Live Draw Controller"])


@router.get("/state", response_model=LiveDrawStateResponse)
def get_live_draw_state() -> LiveDrawStateResponse:
    """Fetch current live draw fixture assignments, drawn teams, and probability matrices."""
    if not state.is_initialized:
        state.initialize_baseline(500)

    state_dict = state.get_live_state_dict()
    return LiveDrawStateResponse(**state_dict)


@router.post("/draw-team", response_model=LiveDrawStateResponse)
async def draw_team_fixtures_endpoint(request: LiveDrawTeamRequest) -> LiveDrawStateResponse:
    """
    UEFA Live Draw Action:
    Draws the 8 opponents (2 per pot: 1 Home, 1 Away) for the selected team,
    validates full-tournament feasibility, re-simulates remaining fixtures in parallel,
    and broadcasts the updated state to WebSocket clients.
    """
    if not state.is_initialized:
        state.initialize_baseline(500)

    team = TEAMS_BY_NAME.get(request.team_name)
    if team is None:
        raise HTTPException(
            status_code=404,
            detail=f"Team '{request.team_name}' not found.",
        )

    try:
        new_state = state.draw_team_fixtures_live(
            team_name=request.team_name,
            num_simulations=request.num_simulations,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Broadcast update to all WebSocket listeners
    await manager.broadcast({
        "type": "STATE_UPDATE",
        "last_drawn_team": request.team_name,
        "data": new_state,
    })

    return LiveDrawStateResponse(**new_state)


@router.post("/reset", response_model=LiveDrawStateResponse)
async def reset_live_draw() -> LiveDrawStateResponse:
    """Reset the live draw fixtures back to 0 and broadcast reset to WebSocket clients."""
    if not state.is_initialized:
        state.initialize_baseline(500)
    else:
        state.reset_live_state()

    state_dict = state.get_live_state_dict()

    # Broadcast reset to all WebSocket listeners
    await manager.broadcast({
        "type": "RESET",
        "data": state_dict,
    })

    return LiveDrawStateResponse(**state_dict)
