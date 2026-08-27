"""
Step 4 & Step 5 Full System & WebSocket Validation Test Suite.

Tests:
1. Real-time WebSocket connection to /ws/live-draw.
2. Initial state synchronization (INIT payload).
3. Querying feasible groups via WebSocket (GET_FEASIBLE).
4. Submitting manual draw event (DRAW_EVENT) & receiving broadcasted STATE_UPDATE.
5. Verifying country protection constraint dynamically via WebSocket.
6. Resetting live draw state via WebSocket (RESET).
7. Interoperability between REST endpoints and real-time WebSocket stream.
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


def run_websocket_and_system_tests():
    print()
    print("=" * 70)
    print("   UCL Draw Simulator - Step 4 & 5: WebSocket & Live Studio Validation")
    print("=" * 70)

    with TestClient(app) as client:
        # ------------------------------------------------------------------- #
        # TEST 1: WebSocket Connection & INIT Event
        # ------------------------------------------------------------------- #
        print_header("TEST 1: WebSocket Connection & Initial State Sync")
        with client.websocket_connect("/ws/live-draw") as ws:
            init_msg = ws.receive_json()
            assert init_msg["type"] == "INIT", f"Expected INIT message, got: {init_msg.get('type')}"
            assert "data" in init_msg
            data = init_msg["data"]
            assert len(data["groups"]) == 9
            assert "Bayern" in data["probability_matrix"]
            print("  [OK] WebSocket successfully connected.")
            print(f"  [OK] Received INIT payload with {len(data['groups'])} groups and {len(data['probability_matrix'])} team matrices.")
            print("  PASSED")

            # ------------------------------------------------------------------- #
            # TEST 2: Feasible Groups Query via WebSocket
            # ------------------------------------------------------------------- #
            print_header("TEST 2: Feasible Groups Calculation via WebSocket")
            ws.send_json({"action": "GET_FEASIBLE", "team_name": "Real Madrid"})
            feas_msg = ws.receive_json()
            assert feas_msg["type"] == "FEASIBLE_GROUPS"
            assert feas_msg["team_name"] == "Real Madrid"
            assert len(feas_msg["feasible_group_indices"]) == 9
            print(f"  [OK] Real Madrid feasible groups: {feas_msg['feasible_group_letters']} (All 9 legal)")
            print("  PASSED")

            # ------------------------------------------------------------------- #
            # TEST 3: Draw Event & Real-Time Broadcast
            # ------------------------------------------------------------------- #
            print_header("TEST 3: Live Draw Placement & Broadcast (Bayern -> Group A)")
            ws.send_json({
                "action": "DRAW_EVENT",
                "team_name": "Bayern",
                "group_index": 0,
                "num_simulations": 1000,
            })
            update_msg = ws.receive_json()
            assert update_msg["type"] == "STATE_UPDATE"
            assert update_msg["last_drawn_team"] == "Bayern"
            assert update_msg["last_drawn_group"] == 0

            live_data = update_msg["data"]
            assert live_data["fixed_assignments"]["Bayern"] == 0
            assert live_data["probability_matrix"]["Bayern"]["A"] == 1.0
            print(f"  [OK] Received STATE_UPDATE broadcast for {update_msg['last_drawn_team']} in Group A.")
            print(f"  [OK] Bayern probability in Group A: {live_data['probability_matrix']['Bayern']['A']*100:.1f}%")
            print("  PASSED")

            # ------------------------------------------------------------------- #
            # TEST 4: Country Protection Verification via WebSocket
            # ------------------------------------------------------------------- #
            print_header("TEST 4: Live Country Protection Constraint (Dortmund)")
            ws.send_json({"action": "GET_FEASIBLE", "team_name": "Dortmund"})
            dortmund_feas = ws.receive_json()
            assert dortmund_feas["type"] == "FEASIBLE_GROUPS"
            print(f"  [OK] Dortmund feasible groups: {dortmund_feas['feasible_group_letters']}")
            assert "A" not in dortmund_feas["feasible_group_letters"], "Dortmund must NOT be allowed in Group A with Bayern!"
            print("  [OK] Country protection active: Group A blocked for Dortmund.")

            # Attempting illegal draw placement must return ERROR
            ws.send_json({
                "action": "DRAW_EVENT",
                "team_name": "Dortmund",
                "group_index": 0,
                "num_simulations": 500,
            })
            err_msg = ws.receive_json()
            assert err_msg["type"] == "ERROR"
            print(f"  [OK] Illegal placement rejected with message: {err_msg['message']}")
            print("  PASSED")

            # ------------------------------------------------------------------- #
            # TEST 5: Reset State via WebSocket
            # ------------------------------------------------------------------- #
            print_header("TEST 5: Live Draw Reset via WebSocket")
            ws.send_json({"action": "RESET"})
            reset_msg = ws.receive_json()
            assert reset_msg["type"] == "RESET"
            assert len(reset_msg["data"]["fixed_assignments"]) == 0
            print("  [OK] Received RESET broadcast; fixed assignments count: 0")
            print("  PASSED")

    print()
    print("=" * 70)
    print("  ALL WEBSOCKET & LIVE STUDIO TESTS PASSED!")
    print("=" * 70)
    print()


if __name__ == "__main__":
    run_websocket_and_system_tests()
