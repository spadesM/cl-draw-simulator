"""
Pydantic API Schemas for the 36-Team UEFA League Phase Draw Simulator.
"""

from __future__ import annotations

from typing import Any
from pydantic import BaseModel, Field


class TeamSchema(BaseModel):
    name: str
    country: str
    pot: int
    coefficient: float


class TeamsDataResponse(BaseModel):
    total_teams: int
    num_pots: int
    teams_per_pot: int
    total_matches: int
    pots: dict[int, list[TeamSchema]]
    teams: list[TeamSchema]
    countries: list[str]
    incompatible_pairs: list[tuple[str, str]]
    cold_countries: list[str]


class SimulationMeta(BaseModel):
    requested_simulations: int
    valid_simulations: int
    total_matches_per_draw: int
    simulation_time_seconds: float
    aggregation_time_seconds: float
    total_time_seconds: float
    drawn_teams_count: int | None = None
    allocated_matches_count: int | None = None


class SimulationResponse(BaseModel):
    meta: SimulationMeta
    matchup_matrix: dict[str, dict[str, float]]
    home_matchup_matrix: dict[str, dict[str, float]]
    away_matchup_matrix: dict[str, dict[str, float]]


class OpponentOdds(BaseModel):
    name: str
    country: str
    pot: int
    coefficient: float
    matchup_probability: float
    home_probability: float
    away_probability: float


class ScheduleDifficulty(BaseModel):
    average_coefficient_sum: float
    easiest_draw_coefficient_sum: float
    hardest_draw_coefficient_sum: float


class TeamInsightsResponse(BaseModel):
    team: TeamSchema
    total_simulations: int
    opponents_by_pot: dict[str, list[OpponentOdds]]
    schedule_difficulty: ScheduleDifficulty


class LiveFixtureSlot(BaseModel):
    name: str
    country: str
    pot: int
    coefficient: float
    location: str  # "Home" or "Away"


class LiveDrawTeamRequest(BaseModel):
    team_name: str
    num_simulations: int = Field(default=500, ge=50, le=5000)


class LiveDrawStateResponse(BaseModel):
    meta: dict[str, Any]
    drawn_teams: list[str]
    allocated_matches_count: int
    team_fixtures: dict[str, dict[str, list[LiveFixtureSlot]]]
    matchup_matrix: dict[str, dict[str, float]]
    home_matchup_matrix: dict[str, dict[str, float]]
    away_matchup_matrix: dict[str, dict[str, float]]


class HealthResponse(BaseModel):
    status: str
    app_name: str
    is_initialized: bool
    baseline_simulations_count: int
