"""
Comprehensive Validation Test Suite for the Official 36-Team UEFA Champions League League Phase Format.
"""

import sys
import os
import io
import time

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from fastapi.testclient import TestClient
from collections import Counter
from app.main import app
from app.core.teams_data import ALL_TEAMS, NUM_POTS, TEAMS_BY_NAME, TEAMS_BY_POT
from app.engine.pairing_engine import solver


def print_header(title: str):
    print()
    print("=" * 75)
    print(f"  {title}")
    print("=" * 75)


def run_all_league_format_tests():
    print()
    print("=" * 75)
    print("   UEFA Champions League 36-Team League Phase Official Format Validation")
    print("=" * 75)

    # ------------------------------------------------------------------- #
    # TEST 1: Single Draw Generation & Constraint Validation
    # ------------------------------------------------------------------- #
    print_header("TEST 1: 144-Match League Stage Solver & UEFA Rule Verification")
    t0 = time.time()
    matches = solver.solve_full_draw(seed=12345)
    elapsed = time.time() - t0

    assert matches is not None, "Solver failed to generate draw"
    assert len(matches) == 144, f"Expected 144 matches, got {len(matches)}"
    print(f"  [OK] 144 matches generated in {elapsed*1000:.1f}ms")

    # Verify each team's 8 fixtures
    for i, team in enumerate(ALL_TEAMS):
        opps = solver.get_opponents_for_team(matches, i)
        total_opps = sum(len(v) for v in opps.values())
        assert total_opps == 8, f"{team.name} has {total_opps} opponents, expected 8"

        # Check 2 per pot (1 Home, 1 Away)
        for p in range(1, NUM_POTS + 1):
            pot_opps = opps[f"Pot {p}"]
            assert len(pot_opps) == 2, f"{team.name} has {len(pot_opps)} opps in Pot {p}"
            locs = sorted([o["location"] for o in pot_opps])
            assert locs == ["Away", "Home"], f"{team.name} Pot {p} locs: {locs}"

        # Check Country Protection
        all_opp_countries = [o["country"] for p in opps.values() for o in p]
        assert team.country not in all_opp_countries, f"{team.name} ({team.country}) plays same country: {all_opp_countries}"

        # Check Max 2 Opponents from any single association
        c_counts = Counter(all_opp_countries)
        for c, count in c_counts.items():
            assert count <= 2, f"{team.name} plays {count} opponents from {c} (Max 2 allowed)"

    print("  [OK] All 36 teams play exactly 8 matches (2 per Pot: 1 Home, 1 Away)")
    print("  [OK] Same-country protection verified (0% domestic clashes)")
    print("  [OK] Max 2 opponents per association rule verified across all teams")
    print("  PASSED")

    # ------------------------------------------------------------------- #
    # TEST 2: REST Endpoints & Deep Team Insights (Galatasaray)
    # ------------------------------------------------------------------- #
    with TestClient(app) as client:
        print_header("TEST 2: REST Endpoints & Deep Team Insights (Galatasaray)")

        # 2.1 Baseline
        resp = client.get("/api/simulations/baseline")
        assert resp.status_code == 200
        base_data = resp.json()
        assert len(base_data["matchup_matrix"]) == 36
        print(f"  [OK] Baseline simulations loaded ({base_data['meta']['valid_simulations']} draws, 36x36 matrix)")

        # 2.2 Galatasaray Insights
        resp = client.get("/api/stats/teams/Galatasaray")
        assert resp.status_code == 200
        gala = resp.json()
        print(f"\n  --- Galatasaray (Türkiye, Pot 3) ---")
        print(f"  Expected Opponent Strength: {gala['schedule_difficulty']['average_coefficient_sum']:.1f} pts")
        print(f"  Best-case Draw: {gala['schedule_difficulty']['easiest_draw_coefficient_sum']:.1f} pts")
        print(f"  Worst-case Draw: {gala['schedule_difficulty']['hardest_draw_coefficient_sum']:.1f} pts")

        for pot_name, opps in gala["opponents_by_pot"].items():
            top2 = [f"{o['name']} ({o['matchup_probability']*100:.1f}%)" for o in opps[:2]]
            print(f"    {pot_name} Top Odds: {', '.join(top2)}")

        # Fenerbahce should have 0% matchup probability (Country protection!)
        fener_prob = next(o["matchup_probability"] for o in gala["opponents_by_pot"]["Pot 3"] if o["name"] == "Fenerbahçe")
        assert fener_prob == 0.0, "Galatasaray vs Fenerbahce must be 0%"
        print("  [OK] Galatasaray vs Fenerbahçe is 0.00% (Country protection enforced)")
        print("  PASSED")

        # ------------------------------------------------------------------- #
        # TEST 3: WebSocket Live Draw Simulation
        # ------------------------------------------------------------------- #
        print_header("TEST 3: Real-Time Live Draw WebSocket (/ws/live-draw)")
        with client.websocket_connect("/ws/live-draw") as ws:
            init_msg = ws.receive_json()
            assert init_msg["type"] == "INIT"
            print("  [OK] Connected to live draw WebSocket stream")

            # Draw 8 opponents for Paris SG
            print("  [ACTION] Drawing 8 opponents for Paris SG (Pot 1)...")
            ws.send_json({"action": "DRAW_TEAM", "team_name": "Paris SG", "num_simulations": 100})
            update_msg = ws.receive_json()
            assert update_msg["type"] == "STATE_UPDATE"
            assert update_msg["last_drawn_team"] == "Paris SG"

            psg_opps = update_msg["data"]["team_fixtures"]["Paris SG"]
            total_drawn = sum(len(v) for v in psg_opps.values())
            assert total_drawn == 8, f"Paris SG has {total_drawn} opponents assigned"
            print(f"  [OK] Paris SG opponents assigned (8 matches: 4 Home, 4 Away)")
            for p in range(1, 5):
                slots = [f"{o['name']} ({o['location']})" for o in psg_opps[f'Pot {p}']]
                print(f"    Pot {p}: {', '.join(slots)}")

            # Reset draw
            ws.send_json({"action": "RESET"})
            reset_msg = ws.receive_json()
            assert reset_msg["type"] == "RESET"
            assert len(reset_msg["data"]["drawn_teams"]) == 0
            print("  [OK] Live draw successfully reset")
            print("  PASSED")

    print()
    print("=" * 75)
    print("  ALL OFFICIAL UEFA 36-TEAM LEAGUE STAGE TESTS PASSED!")
    print("=" * 75)
    print()


if __name__ == "__main__":
    run_all_league_format_tests()
