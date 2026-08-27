"""
WebSocket Connection Manager & Real-Time Live Draw Broadcast Server.
"""

from __future__ import annotations

import json
from typing import Any
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.core.state import state
from app.core.teams_data import TEAMS_BY_NAME

router = APIRouter(tags=["WebSockets"])


class ConnectionManager:
    """Manages active WebSocket connections and broadcasts real-time draw events."""

    def __init__(self) -> None:
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self.active_connections.append(websocket)
        if not state.is_initialized:
            state.initialize_baseline(500)

        initial_payload = {
            "type": "INIT",
            "data": state.get_live_state_dict(),
        }
        await websocket.send_json(initial_payload)

    def disconnect(self, websocket: WebSocket) -> None:
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict[str, Any]) -> None:
        """Broadcast a message to all connected clients."""
        for connection in list(self.active_connections):
            try:
                await connection.send_json(message)
            except Exception:
                self.disconnect(connection)


manager = ConnectionManager()


@router.websocket("/ws/live-draw")
async def live_draw_websocket(websocket: WebSocket) -> None:
    """
    Bidirectional WebSocket endpoint for the UEFA Live Draw Studio.
    Supports real-time team fixture draws, resets, and live probability streaming.
    """
    await manager.connect(websocket)
    try:
        while True:
            raw_data = await websocket.receive_text()
            try:
                msg = json.loads(raw_data)
            except Exception:
                await websocket.send_json({"type": "ERROR", "message": "Invalid JSON format"})
                continue

            action = msg.get("action", "").upper()

            if action == "PING":
                await websocket.send_json({"type": "PONG"})

            elif action == "DRAW_TEAM":
                team_name = msg.get("team_name")
                num_simulations = msg.get("num_simulations", 300)

                if not team_name or team_name not in TEAMS_BY_NAME:
                    await websocket.send_json({
                        "type": "ERROR",
                        "message": f"Invalid team_name: {team_name}",
                    })
                    continue

                try:
                    new_state = state.draw_team_fixtures_live(
                        team_name=team_name,
                        num_simulations=num_simulations,
                    )
                    await manager.broadcast({
                        "type": "STATE_UPDATE",
                        "last_drawn_team": team_name,
                        "data": new_state,
                    })
                except Exception as e:
                    await websocket.send_json({
                        "type": "ERROR",
                        "message": str(e),
                    })

            elif action == "RESET":
                state.reset_live_state()
                await manager.broadcast({
                    "type": "RESET",
                    "data": state.get_live_state_dict(),
                })

            else:
                await websocket.send_json({
                    "type": "ERROR",
                    "message": f"Unknown action: {action}",
                })

    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception:
        manager.disconnect(websocket)
