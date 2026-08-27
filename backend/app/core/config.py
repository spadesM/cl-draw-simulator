"""Application configuration."""

from pydantic import BaseModel


class Settings(BaseModel):
    """Application settings."""
    app_name: str = "UCL Draw Simulator"
    debug: bool = True
    default_num_simulations: int = 1_000
    max_simulations: int = 10_000
    num_workers: int | None = None  # None = use all CPU cores
    cors_origins: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]


settings = Settings()
