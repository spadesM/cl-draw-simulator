"""
Comprehensive Test Suite for Live Feed Ingestion & Auto-Pilot Stream System.
"""

import sys
import os
import io
import time

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from fastapi.testclient import TestClient
from app.main import app
from app.core.state import state


def test_live_feed_system():
    print()
    print("=" * 75)
    print("   Live Feed Ingestion & Auto-Pilot Stream Test Suite")
    print("=" * 75)

    with TestClient(app) as client:
        # Reset state first
        state.reset_live_state()

        # 1. Test Initial Feed Status
        print("\n[TEST 1] Check Initial Feed Status...")
        resp = client.get("/api/draw/feed/status")
        assert resp.status_code == 200, f"Status code: {resp.status_code}"
        status_data = resp.json()
        assert status_data["is_streaming"] is False
        assert status_data["drawn_count"] == 0
        print("  [OK] Feed status reports idle / not streaming.")

        # 2. Test External Webhook Ingestion (Single Event: Galatasaray)
        print("\n[TEST 2] Ingest Single Live Webhook Event (Galatasaray)...")
        resp = client.post(
            "/api/draw/feed/webhook",
            json={"team_name": "Galatasaray", "num_simulations": 100},
        )
        assert resp.status_code == 200, f"Webhook error: {resp.text}"
        data = resp.json()
        assert data["status"] == "success"
        assert data["team_name"] == "Galatasaray"
        assert data["drawn_count"] == 1
        assert data["allocated_matches_count"] == 8
        print("  [OK] Webhook successfully processed Galatasaray (8 legal matches locked).")

        # 3. Test Webhook Duplicate Prevention
        print("\n[TEST 3] Duplicate Webhook Ingestion Prevention...")
        resp = client.post(
            "/api/draw/feed/webhook",
            json={"team_name": "Galatasaray", "num_simulations": 100},
        )
        assert resp.status_code == 200
        assert resp.json()["status"] == "already_drawn"
        print("  [OK] Duplicate draw prevented gracefully.")

        # 4. Test WebSocket Integration for Auto-Stream Events
        print("\n[TEST 4] Test WebSocket Live Stream Broadcast...")
        with client.websocket_connect("/ws/live-draw") as ws:
            init_msg = ws.receive_json()
            assert init_msg["type"] == "INIT"

            # Ingest Real Madrid via Webhook
            resp = client.post(
                "/api/draw/feed/webhook",
                json={"team_name": "Real Madrid", "num_simulations": 100},
            )
            assert resp.status_code == 200

            # WebSocket client should receive STATE_UPDATE
            ws_msg = ws.receive_json()
            assert ws_msg["type"] == "STATE_UPDATE"
            assert ws_msg["last_drawn_team"] == "Real Madrid"
            assert "Real Madrid" in ws_msg["data"]["drawn_teams"]
            print("  [OK] WebSocket broadcast received for live webhook draw.")

        # 5. Test Start / Stop Auto-Stream
        print("\n[TEST 5] Test Start / Stop Auto-Stream Endpoints...")
        start_resp = client.post(
            "/api/draw/feed/start-stream",
            json={"interval_seconds": 1.0, "num_simulations": 50},
        )
        assert start_resp.status_code == 200
        assert start_resp.json()["is_streaming"] is True
        print("  [OK] Auto-stream started successfully.")

        time.sleep(1.5)  # Wait for 1-2 draws to occur

        stop_resp = client.post("/api/draw/feed/stop-stream")
        assert stop_resp.status_code == 200
        assert stop_resp.json()["is_streaming"] is False
        print(f"  [OK] Auto-stream stopped. Total drawn teams: {stop_resp.json()['drawn_count']}")

        # Reset state at end of tests
        state.reset_live_state()

    print()
    print("=" * 75)
    print("   ALL LIVE FEED & AUTO-STREAM TESTS PASSED!")
    print("=" * 75)


if __name__ == "__main__":
    test_live_feed_system()
