"""
Step 3 Validation Script: FastAPI REST Endpoints & Data Aggregation.

Tests:
1. Health & Root endpoints (/health, /)
2. Teams metadata (/api/teams, /api/teams/{team_name})
3. Baseline simulation probabilities (/api/simulations/baseline)
4. On-demand custom simulations (/api/simulations/run)
5. Pot and Country level statistics (/api/stats/pots, /api/stats/countries)
6. Deep team analytics (/api/stats/teams/Galatasaray, Real Madrid)
7. Live Draw endpoints (feasible groups, draw event, country protection constraint, reset)
"""

import sys
import os
import io
import time

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from fastapi.testclient import TestClient
from app.main import app


def print_header(title: str):
    print()
    print("=" * 70)
    print(f"  {title}")
    print("=" * 70)


def run_all_step3_tests():
    print()
    print("=" * 70)
    print("   UCL Draw Simulator - Step 3: FastAPI REST API & Data Aggregation")
    print("=" * 70)

    # Use TestClient with lifespan context
    with TestClient(app) as client:
        # ------------------------------------------------------------------- #
        # TEST 1: Health & Root
        # ------------------------------------------------------------------- #
        print_header("TEST 1: Health & Root Endpoints")
        resp = client.get("/")
        assert resp.status_code == 200, f"Root failed: {resp.text}"
        print(f"  [OK] GET / -> {resp.json()}")

        resp = client.get("/health")
        assert resp.status_code == 200, f"Health failed: {resp.text}"
        health_data = resp.json()
        assert health_data["status"] == "healthy"
        assert health_data["is_initialized"] is True
        assert health_data["baseline_simulations_count"] >= 9500
        print(f"  [OK] GET /health -> Status: {health_data['status']}, Baseline Sims: {health_data['baseline_simulations_count']:,}")
        print("  PASSED")

        # ------------------------------------------------------------------- #
        # TEST 2: Teams & Metadata
        # ------------------------------------------------------------------- #
        print_header("TEST 2: Teams & Metadata API (/api/teams)")
        resp = client.get("/api/teams")
        assert resp.status_code == 200
        teams_data = resp.json()
        assert teams_data["total_teams"] == 36
        assert len(teams_data["pots"]) == 4
        assert len(teams_data["countries"]) == 16
        print(f"  [OK] Total teams: {teams_data['total_teams']}")
        print(f"  [OK] Pots count: {len(teams_data['pots'])} (9 teams per pot)")
        print(f"  [OK] Countries: {len(teams_data['countries'])}")
        print(f"  [OK] Incompatible pairs: {teams_data['incompatible_pairs']}")
        print(f"  [OK] Cold countries: {teams_data['cold_countries']}")

        # Single team lookup
        resp = client.get("/api/teams/Galatasaray")
        assert resp.status_code == 200
        gala = resp.json()
        assert gala["name"] == "Galatasaray"
        assert gala["country"] == "Türkiye"
        assert gala["pot"] == 3
        print(f"  [OK] GET /api/teams/Galatasaray -> Pot {gala['pot']}, {gala['country']}, Coeff: {gala['coefficient']}")

        # 404 for unknown team
        resp = client.get("/api/teams/UnknownFC")
        assert resp.status_code == 404
        print("  [OK] 404 returned correctly for invalid team name")
        print("  PASSED")

        # ------------------------------------------------------------------- #
        # TEST 3: Baseline Simulation Dataset
        # ------------------------------------------------------------------- #
        print_header("TEST 3: Baseline Simulations API (/api/simulations/baseline)")
        start = time.time()
        resp = client.get("/api/simulations/baseline")
        elapsed = time.time() - start
        assert resp.status_code == 200
        sim_data = resp.json()
        assert "probability_matrix" in sim_data
        assert "matchup_matrix" in sim_data
        assert "meta" in sim_data
        print(f"  [OK] Response time: {elapsed*1000:.1f}ms (Cached in memory)")
        print(f"  [OK] Meta: {sim_data['meta']}")
        print(f"  [OK] Prob matrix rows: {len(sim_data['probability_matrix'])} teams")
        print(f"  [OK] Matchup matrix rows: {len(sim_data['matchup_matrix'])} teams")
        print("  PASSED")

        # ------------------------------------------------------------------- #
        # TEST 4: On-Demand Custom Simulation
        # ------------------------------------------------------------------- #
        print_header("TEST 4: Custom Simulations API (/api/simulations/run)")
        start = time.time()
        resp = client.post("/api/simulations/run", json={"num_simulations": 2000})
        elapsed = time.time() - start
        assert resp.status_code == 200
        custom_sim = resp.json()
        print(f"  [OK] 2,000 custom simulations completed in {elapsed:.2f}s")
        print(f"  [OK] Valid results: {custom_sim['meta']['valid_simulations']}")
        print("  PASSED")

        # ------------------------------------------------------------------- #
        # TEST 5: Pot & Country Level Statistics
        # ------------------------------------------------------------------- #
        print_header("TEST 5: Pot & Country Statistics API (/api/stats)")
        resp = client.get("/api/stats/pots")
        assert resp.status_code == 200
        pots_res = resp.json()
        assert len(pots_res["pot_stats"]) == 4
        for pot_id, pstat in pots_res["pot_stats"].items():
            print(f"  [OK] Pot {pot_id}: Avg Coeff = {pstat['avg_coefficient']:.1f}, Teams = {len(pstat['teams'])}")

        resp = client.get("/api/stats/countries")
        assert resp.status_code == 200
        country_res = resp.json()
        for cname in ["England", "Spain", "Germany", "Türkiye"]:
            cstat = country_res["country_stats"][cname]
            print(f"  [OK] {cname:<10}: {cstat['num_teams']} teams, Same-group clash P = {cstat['same_group_probability']*100:.2f}%")
        print("  PASSED")

        # ------------------------------------------------------------------- #
        # TEST 6: Team-Specific Deep Insights (/api/stats/teams/{team_name})
        # ------------------------------------------------------------------- #
        print_header("TEST 6: Team Analytics API (/api/stats/teams/{team_name})")
        for test_team in ["Galatasaray", "Real Madrid", "Bayern"]:
            resp = client.get(f"/api/stats/teams/{test_team}")
            assert resp.status_code == 200
            t_data = resp.json()
            print(f"\n  --- {t_data['team']['name']} ({t_data['team']['country']}, Pot {t_data['team']['pot']}) ---")
            print(f"    Most Likely Group: {t_data['most_likely_group']}")
            print(f"    Top 3 Opponents:")
            for opp in t_data["top_opponents"][:3]:
                print(f"      - {opp['name']} (Pot {opp['pot']}): {opp['probability']*100:.1f}%")
            print(f"    Hardest Group: {t_data['hardest_group']} (Avg Opponent Coeff: {t_data['group_difficulty'].get(t_data['hardest_group'], 0)})")
            print(f"    Easiest Group: {t_data['easiest_group']} (Avg Opponent Coeff: {t_data['group_difficulty'].get(t_data['easiest_group'], 0)})")
        print("\n  PASSED")

        # ------------------------------------------------------------------- #
        # TEST 7: Live Draw Feasibility & Event Processing (/api/draw)
        # ------------------------------------------------------------------- #
        print_header("TEST 7: Live Draw Engine API (/api/draw)")

        # 7.1 Check feasible groups for Bayern when no teams are drawn
        resp = client.post("/api/draw/feasible-groups", json={"team_name": "Bayern"})
        assert resp.status_code == 200
        feas = resp.json()
        assert len(feas["feasible_group_indices"]) == 9
        print(f"  [OK] Bayern initial feasible groups: {feas['feasible_group_letters']} (All 9 valid)")

        # 7.2 Draw Bayern into Group A (index 0)
        print("  [ACTION] Drawing Bayern into Group A (index 0)...")
        resp = client.post("/api/draw/event", json={"team_name": "Bayern", "group_index": 0, "num_simulations": 1000})
        assert resp.status_code == 200
        live_state = resp.json()
        assert live_state["fixed_assignments"].get("Bayern") == 0
        assert len(live_state["groups"][0]["teams"]) == 1
        assert live_state["groups"][0]["teams"][0]["name"] == "Bayern"
        print("  [OK] Bayern successfully placed in Group A.")
        print(f"  [OK] Bayern Group A probability in live state: {live_state['probability_matrix']['Bayern']['A']*100:.1f}% (Expect 100%)")
        assert live_state['probability_matrix']['Bayern']['A'] == 1.0

        # 7.3 Feasible groups for Dortmund (Germany) - Should NOT include Group A (Country protection!)
        resp = client.post("/api/draw/feasible-groups", json={"team_name": "Dortmund"})
        assert resp.status_code == 200
        dortmund_feas = resp.json()
        print(f"  [OK] Dortmund feasible groups after Bayern placed in Group A: {dortmund_feas['feasible_group_letters']}")
        assert "A" not in dortmund_feas["feasible_group_letters"], "Dortmund must NOT be allowed in Group A with Bayern!"
        print("  [OK] Country protection dynamically enforced: Dortmund cannot enter Group A!")

        # 7.4 Trying to place Dortmund in Group A must fail with 400 Bad Request
        resp = client.post("/api/draw/event", json={"team_name": "Dortmund", "group_index": 0, "num_simulations": 500})
        assert resp.status_code == 400
        print(f"  [OK] 400 Bad Request properly returned when violating constraint: {resp.json()['detail']}")

        # 7.5 Reset Live Draw
        print("  [ACTION] Resetting live draw state...")
        resp = client.post("/api/draw/reset")
        assert resp.status_code == 200
        reset_state = resp.json()
        assert len(reset_state["fixed_assignments"]) == 0
        print("  [OK] Live draw state reset back to clean baseline.")
        print("  PASSED")

    print()
    print("=" * 70)
    print("  ALL REST API TESTS PASSED - Step 3 is complete!")
    print("=" * 70)
    print()


if __name__ == "__main__":
    run_all_step3_tests()
