"""
FastAPI Main Application Entry Point.
"""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.draw import router as draw_router
from app.api.feed import router as feed_router
from app.api.schemas import HealthResponse
from app.api.simulations import router as simulations_router
from app.api.stats import router as stats_router
from app.api.teams import router as teams_router
from app.api.ws import router as ws_router
from app.core.config import settings
from app.core.state import state


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Application lifespan: initialize baseline dataset and start 3s continuous poller."""
    print("[INIT] Initializing UCL Draw Simulator baseline dataset...")
    state.initialize_baseline(num_simulations=50)
    print(f"[READY] Baseline ready ({len(state.baseline_simulations):,} draws).")

    # Auto-start 3-second continuous live feed poller
    from app.api.feed import _url_poller_worker
    poller_task = asyncio.create_task(
        _url_poller_worker(
            feed_url="https://www.uefa.com/uefachampionsleague/draws/",
            poll_interval=3.0,
            num_simulations=50,
        )
    )
    print("[LIVE SYNC] Continuous 3-second live URL poller daemon started.")

    yield

    poller_task.cancel()
    print("[SHUTDOWN] UCL Draw Simulator shutting down.")


app = FastAPI(
    title=settings.app_name,
    description="High-performance UCL Draw Monte Carlo Simulation Engine & Live Draw Studio API",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API Routers
app.include_router(teams_router, prefix="/api")
app.include_router(simulations_router, prefix="/api")
app.include_router(stats_router, prefix="/api")
app.include_router(draw_router, prefix="/api")
app.include_router(feed_router, prefix="/api")
app.include_router(ws_router)


@app.get("/", tags=["Health"])
def root() -> dict[str, str]:
    return {
        "app": settings.app_name,
        "status": "online",
        "docs": "/docs",
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
def health() -> HealthResponse:
    return HealthResponse(
        status="healthy",
        app_name=settings.app_name,
        is_initialized=state.is_initialized,
        baseline_simulations_count=len(state.baseline_simulations),
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
