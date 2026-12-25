"""
Live Feed Ingestion & Automated Live Stream (Auto-Pilot) Router.
Enables real-time webhook events, automated stream simulation, live URL polling, and feed synchronization.
"""

from __future__ import annotations

import asyncio
import re
from typing import Any
import urllib.request
import urllib.error
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.api.ws import manager
from app.core.state import state
from app.core.teams_data import ALL_TEAMS, NUM_POTS, TEAMS_BY_NAME, TEAMS_BY_POT

router = APIRouter(prefix="/draw/feed", tags=["Live Feed & Auto-Stream"])


class WebhookFeedRequest(BaseModel):
    team_name: str
    num_simulations: int = Field(default=300, ge=50, le=5000)


class StartStreamRequest(BaseModel):
    interval_seconds: float = Field(default=3.0, ge=0.5, le=30.0)
    num_simulations: int = Field(default=200, ge=50, le=2000)


class StartUrlPollerRequest(BaseModel):
    feed_url: str
    poll_interval_seconds: float = Field(default=3.0, ge=1.0, le=60.0)
    num_simulations: int = Field(default=200, ge=50, le=1000)


class StreamStatusResponse(BaseModel):
    is_streaming: bool
    is_url_polling: bool = False
    active_feed_url: str | None = None
    interval_seconds: float
    drawn_count: int
    total_teams: int = 36
    last_drawn_team: str | None = None


# State tracker for auto-stream & URL poller workers
_stream_task: asyncio.Task[None] | None = None
_poller_task: asyncio.Task[None] | None = None
_is_streaming: bool = False
_is_url_polling: bool = False
_active_feed_url: str | None = None
_current_interval: float = 3.0


# --------------------------------------------------------------------------- #
#  Auto-Stream Worker (Timed Rehearsal / Mock Ceremony)
# --------------------------------------------------------------------------- #

async def _stream_worker(interval_seconds: float, num_simulations: int) -> None:
    """Background worker that pulls undrawn teams pot-by-pot on a timer."""
    global _is_streaming
    _is_streaming = True

    try:
        if not state.is_initialized:
            state.initialize_baseline(500)

        for pot in range(1, NUM_POTS + 1):
            pot_teams = [
                t for t in TEAMS_BY_POT[pot]
                if t.name not in state.live_drawn_teams
            ]

            for team in pot_teams:
                if not _is_streaming:
                    return

                try:
                    new_state = state.draw_team_fixtures_live(
                        team_name=team.name,
                        num_simulations=num_simulations,
                    )
                    await manager.broadcast({
                        "type": "STATE_UPDATE",
                        "last_drawn_team": team.name,
                        "data": new_state,
                    })
                    await manager.broadcast({
                        "type": "FEED_STATUS",
                        "is_streaming": True,
                        "last_drawn_team": team.name,
                        "drawn_count": len(state.live_drawn_teams),
                    })
                except Exception as e:
                    print(f"Auto-stream error for {team.name}: {e}")

                await asyncio.sleep(interval_seconds)

        # Finished all 36 teams
        _is_streaming = False
        await manager.broadcast({
            "type": "FEED_STATUS",
            "is_streaming": False,
            "status": "COMPLETED",
            "drawn_count": len(state.live_drawn_teams),
        })

    except asyncio.CancelledError:
        _is_streaming = False
        await manager.broadcast({
            "type": "FEED_STATUS",
            "is_streaming": False,
            "status": "STOPPED",
            "drawn_count": len(state.live_drawn_teams),
        })
    except Exception as e:
        _is_streaming = False
        print(f"Stream worker encountered error: {e}")


# --------------------------------------------------------------------------- #
#  Live URL Poller Worker (Scrapes / Polls Live Tickers & Live Blogs)
# --------------------------------------------------------------------------- #

_poller_activity_log: list[dict[str, Any]] = []


def _fetch_url_content(url: str) -> str:
    """Fetch text from a live URL with browser User-Agent and short timeout."""
    try:
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
                "Accept": "text/html,application/json,text/plain,*/*",
                "Accept-Language": "en-US,en;q=0.9",
            },
        )
        with urllib.request.urlopen(req, timeout=4) as response:
            return response.read().decode("utf-8", errors="ignore")
    except Exception as e:
        return ""


async def _url_poller_worker(
    feed_url: str,
    poll_interval: float = 3.0,
    num_simulations: int = 50,
) -> None:
    """
    Continuous 3-second live feed poller worker.
    Scrapes the live URL every 3s, extracts any drawn clubs / matchups,
    synchronizes tournament draw state, and broadcasts via WebSockets.
    """
    global _is_url_polling, _poller_activity_log
    _is_url_polling = True
    import time
    from datetime import datetime

    print(f"[3s Live Poller] Started continuous sync worker on: {feed_url} (Interval: {poll_interval}s)")

    try:
        while _is_url_polling:
            now_str = datetime.now().strftime("%H:%M:%S")
            content = await asyncio.to_thread(_fetch_url_content, feed_url)

            new_teams_found = []
            if content:
                for team in ALL_TEAMS:
                    if team.name in state.live_drawn_teams:
                        continue

                    # Search for team name mention with word boundary
                    pattern = rf"\b{re.escape(team.name)}\b"
                    if re.search(pattern, content, re.IGNORECASE):
                        new_teams_found.append(team.name)
                        print(f"[3s Live Poller] Detected new draw event from feed: {team.name}")
                        try:
                            new_state = state.draw_team_fixtures_live(
                                team_name=team.name,
                                num_simulations=num_simulations,
                            )
                            await manager.broadcast({
                                "type": "STATE_UPDATE",
                                "last_drawn_team": team.name,
                                "data": new_state,
                            })
                        except Exception as err:
                            print(f"[3s Live Poller] Error applying draw for {team.name}: {err}")

            # Record activity entry
            entry = {
                "timestamp": now_str,
                "url": feed_url,
                "status": "OK" if content else "FETCH_EMPTY_OR_BLOCKED",
                "bytes_received": len(content),
                "new_teams_found": new_teams_found,
                "total_drawn": len(state.live_drawn_teams),
            }
            _poller_activity_log.insert(0, entry)
            _poller_activity_log = _poller_activity_log[:30]

            # Broadcast heartbeat to UI
            await manager.broadcast({
                "type": "POLLER_HEARTBEAT",
                "is_url_polling": True,
                "feed_url": feed_url,
                "interval_seconds": poll_interval,
                "last_polled_at": now_str,
                "bytes_received": len(content),
                "drawn_count": len(state.live_drawn_teams),
                "new_teams_found": new_teams_found,
            })

            await asyncio.sleep(poll_interval)

    except asyncio.CancelledError:
        _is_url_polling = False
        print("[3s Live Poller] Continuous sync worker cancelled.")
    except Exception as e:
        _is_url_polling = False
        print(f"[3s Live Poller] Error: {e}")


# --------------------------------------------------------------------------- #
#  Endpoints
# --------------------------------------------------------------------------- #

@router.get("/sources")
def get_curated_feed_sources() -> list[dict[str, str]]:
    """Return active curated live feed sources and ticker endpoints for the UEFA draw."""
    return [
        {
            "name": "Official UEFA Champions League Draw Live Page",
            "url": "https://www.uefa.com/uefachampionsleague/draws/",
            "type": "Official Live Stream & Ticker",
            "description": "UEFA official live draw center for the 36-team league phase.",
        },
        {
            "name": "Standard Sport Live Ticker",
            "url": "https://www.standard.co.uk/sport/football/champions-league-draw-live-stream-tv-pots-teams-uefa-2024-2025-b1178900.html",
            "type": "Live Text Ticker",
            "description": "Minute-by-minute text blog covering each ball drawn.",
        },
        {
            "name": "Live Webhook Endpoint (Local / Cloud)",
            "url": "http://localhost:8000/api/draw/feed/webhook",
            "type": "Direct Webhook",
            "description": "Fastest zero-latency event bridge (e.g. POST {'team_name': 'Galatasaray'}).",
        },
    ]


class ExactOpponentItem(BaseModel):
    name: str
    location: str = Field(description="'Home' or 'Away'")


class SetExactOpponentsRequest(BaseModel):
    team_name: str
    opponents: list[ExactOpponentItem]
    num_simulations: int = Field(default=100, ge=10, le=2000)


@router.post("/set-team-opponents")
async def set_team_opponents_endpoint(request: SetExactOpponentsRequest) -> dict[str, Any]:
    """
    Set exact real-life drawn fixtures for a team, lock them into the draw,
    recalculate conditional odds for remaining matches, and broadcast via WebSocket.
    """
    if not state.is_initialized:
        state.initialize_baseline(50)

    team = TEAMS_BY_NAME.get(request.team_name)
    if team is None:
        raise HTTPException(
            status_code=404,
            detail=f"Team '{request.team_name}' not found.",
        )

    try:
        new_state = state.set_exact_team_fixtures(
            team_name=request.team_name,
            opponents=[o.dict() for o in request.opponents],
            num_simulations=request.num_simulations,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    await manager.broadcast({
        "type": "STATE_UPDATE",
        "last_drawn_team": request.team_name,
        "data": new_state,
    })

    return {
        "status": "success",
        "team_name": request.team_name,
        "drawn_count": len(state.live_drawn_teams),
        "allocated_matches_count": len(state.live_allocated_matches),
        "data": new_state,
    }


@router.post("/load-official-draw")
async def load_official_draw_endpoint() -> dict[str, Any]:
    """
    Load the official real-life drawn fixtures for Real Madrid, Man City, Barcelona, Arsenal,
    and solve all 36 teams completely.
    """
    if not state.is_initialized:
        state.initialize_baseline(50)

    new_state = state.load_official_preset()

    await manager.broadcast({
        "type": "STATE_UPDATE",
        "last_drawn_team": "Real Madrid",
        "data": new_state,
    })

    return {
        "status": "success",
        "drawn_count": len(state.live_drawn_teams),
        "data": new_state,
    }


@router.post("/webhook")
async def ingest_live_webhook(request: WebhookFeedRequest) -> dict[str, Any]:
    """
    Ingest a single live draw event from an external feed, webhook, or operator.
    Instantly solves legal fixtures, updates odds, and broadcasts via WebSocket.
    """
    if not state.is_initialized:
        state.initialize_baseline(50)

    team = TEAMS_BY_NAME.get(request.team_name)
    if team is None:
        raise HTTPException(
            status_code=404,
            detail=f"Team '{request.team_name}' not found.",
        )

    if request.team_name in state.live_drawn_teams:
        return {
            "status": "already_drawn",
            "team_name": request.team_name,
            "drawn_count": len(state.live_drawn_teams),
        }

    try:
        new_state = state.draw_team_fixtures_live(
            team_name=request.team_name,
            num_simulations=request.num_simulations,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    await manager.broadcast({
        "type": "STATE_UPDATE",
        "last_drawn_team": request.team_name,
        "data": new_state,
    })

    return {
        "status": "success",
        "team_name": request.team_name,
        "drawn_count": len(state.live_drawn_teams),
        "allocated_matches_count": len(state.live_allocated_matches),
    }


@router.post("/start-stream")
async def start_auto_stream(request: StartStreamRequest) -> StreamStatusResponse:
    """
    Start an automated background stream that draws clubs pot-by-pot on a timer.
    """
    global _stream_task, _is_streaming, _current_interval

    if _is_streaming and _stream_task and not _stream_task.done():
        return StreamStatusResponse(
            is_streaming=True,
            is_url_polling=_is_url_polling,
            active_feed_url=_active_feed_url,
            interval_seconds=_current_interval,
            drawn_count=len(state.live_drawn_teams),
            last_drawn_team=state.live_drawn_teams[-1] if state.live_drawn_teams else None,
        )

    _current_interval = request.interval_seconds
    _stream_task = asyncio.create_task(
        _stream_worker(
            interval_seconds=request.interval_seconds,
            num_simulations=request.num_simulations,
        )
    )

    await manager.broadcast({
        "type": "FEED_STATUS",
        "is_streaming": True,
        "status": "STARTED",
        "interval_seconds": _current_interval,
    })

    return StreamStatusResponse(
        is_streaming=True,
        is_url_polling=_is_url_polling,
        active_feed_url=_active_feed_url,
        interval_seconds=_current_interval,
        drawn_count=len(state.live_drawn_teams),
        last_drawn_team=state.live_drawn_teams[-1] if state.live_drawn_teams else None,
    )


@router.post("/stop-stream")
async def stop_auto_stream() -> StreamStatusResponse:
    """
    Stop/pause the active auto-stream background worker.
    """
    global _stream_task, _is_streaming

    _is_streaming = False
    if _stream_task and not _stream_task.done():
        _stream_task.cancel()
        _stream_task = None

    await manager.broadcast({
        "type": "FEED_STATUS",
        "is_streaming": False,
        "status": "STOPPED",
        "drawn_count": len(state.live_drawn_teams),
    })

    return StreamStatusResponse(
        is_streaming=False,
        is_url_polling=_is_url_polling,
        active_feed_url=_active_feed_url,
        interval_seconds=_current_interval,
        drawn_count=len(state.live_drawn_teams),
        last_drawn_team=state.live_drawn_teams[-1] if state.live_drawn_teams else None,
    )


@router.post("/start-url-poller")
async def start_url_poller(request: StartUrlPollerRequest) -> StreamStatusResponse:
    """
    Start background polling of an external live blog / ticker URL.
    """
    global _poller_task, _is_url_polling, _active_feed_url

    if _is_url_polling and _poller_task and not _poller_task.done():
        _poller_task.cancel()

    _active_feed_url = request.feed_url
    _poller_task = asyncio.create_task(
        _url_poller_worker(
            feed_url=request.feed_url,
            poll_interval=request.poll_interval_seconds,
            num_simulations=request.num_simulations,
        )
    )

    return StreamStatusResponse(
        is_streaming=_is_streaming,
        is_url_polling=True,
        active_feed_url=_active_feed_url,
        interval_seconds=request.poll_interval_seconds,
        drawn_count=len(state.live_drawn_teams),
        last_drawn_team=state.live_drawn_teams[-1] if state.live_drawn_teams else None,
    )


@router.post("/stop-url-poller")
async def stop_url_poller() -> StreamStatusResponse:
    """
    Stop the live URL poller worker.
    """
    global _poller_task, _is_url_polling, _active_feed_url

    _is_url_polling = False
    _active_feed_url = None
    if _poller_task and not _poller_task.done():
        _poller_task.cancel()
        _poller_task = None

    return StreamStatusResponse(
        is_streaming=_is_streaming,
        is_url_polling=False,
        active_feed_url=None,
        interval_seconds=_current_interval,
        drawn_count=len(state.live_drawn_teams),
        last_drawn_team=state.live_drawn_teams[-1] if state.live_drawn_teams else None,
    )


@router.post("/complete-draw")
async def complete_full_draw_endpoint() -> dict[str, Any]:
    """
    Instantly complete all remaining undrawn teams with a 100% valid UEFA 144-match tournament schedule.
    Broadcasts the completed draw state to all WebSocket clients.
    """
    if not state.is_initialized:
        state.initialize_baseline(500)

    try:
        new_state = state.complete_full_draw()
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    await manager.broadcast({
        "type": "STATE_UPDATE",
        "last_drawn_team": state.live_drawn_teams[-1] if state.live_drawn_teams else None,
        "data": new_state,
    })

    return new_state


@router.get("/poller-logs")
def get_poller_logs() -> list[dict[str, Any]]:
    """Get the recent 3-second live poller activity logs."""
    return _poller_activity_log


@router.get("/status", response_model=StreamStatusResponse)
def get_stream_status() -> StreamStatusResponse:
    """
    Get the current live feed / auto-stream / url-poller status.
    """
    return StreamStatusResponse(
        is_streaming=_is_streaming,
        is_url_polling=_is_url_polling,
        active_feed_url=_active_feed_url,
        interval_seconds=_current_interval,
        drawn_count=len(state.live_drawn_teams),
        last_drawn_team=state.live_drawn_teams[-1] if state.live_drawn_teams else None,
    )
