export interface Team {
  name: string;
  country: string;
  pot: number;
  coefficient: number;
}

export interface TeamsDataResponse {
  total_teams: number;
  num_pots: number;
  teams_per_pot: number;
  total_matches: number;
  pots: Record<number, Team[]>;
  teams: Team[];
  countries: string[];
  incompatible_pairs: [string, string][];
  cold_countries: string[];
}

export interface SimulationMeta {
  requested_simulations: number;
  valid_simulations: number;
  total_matches_per_draw: number;
  simulation_time_seconds: number;
  aggregation_time_seconds: number;
  total_time_seconds: number;
  drawn_teams_count?: number;
  allocated_matches_count?: number;
}

export interface SimulationResponse {
  meta: SimulationMeta;
  matchup_matrix: Record<string, Record<string, number>>;
  home_matchup_matrix: Record<string, Record<string, number>>;
  away_matchup_matrix: Record<string, Record<string, number>>;
}

export interface OpponentOdds {
  name: string;
  country: string;
  pot: number;
  coefficient: number;
  matchup_probability: number;
  home_probability: number;
  away_probability: number;
}

export interface ScheduleDifficulty {
  average_coefficient_sum: number;
  easiest_draw_coefficient_sum: number;
  hardest_draw_coefficient_sum: number;
}

export interface TeamInsights {
  team: Team;
  total_simulations: number;
  opponents_by_pot: Record<string, OpponentOdds[]>;
  schedule_difficulty: ScheduleDifficulty;
}

export interface LiveFixtureSlot {
  name: string;
  country: string;
  pot: number;
  coefficient: number;
  location: "Home" | "Away";
}

export type OpponentProbability = OpponentOdds;

export interface LiveGroup {
  group_index: number;
  group_letter: string;
  teams: Team[];
}

export interface LiveDrawState {
  meta: Record<string, any>;
  drawn_teams: string[];
  allocated_matches_count: number;
  team_fixtures: Record<string, Record<string, LiveFixtureSlot[]>>;
  matchup_matrix: Record<string, Record<string, number>>;
  home_matchup_matrix: Record<string, Record<string, number>>;
  away_matchup_matrix: Record<string, Record<string, number>>;
}

export interface WebSocketMessage {
  type: "INIT" | "STATE_UPDATE" | "RESET" | "ERROR" | "PONG";
  data?: LiveDrawState;
  last_drawn_team?: string;
  message?: string;
}
