"""Pydantic schemas for leaderboard data."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class LeaderboardEntry(BaseModel):
    """A single leaderboard entry."""
    rank: int
    player_id: str
    username: str
    region: str
    composite_score: float = Field(description="Weighted composite score used for ranking")
    total_score: int
    avg_kd_ratio: float
    total_deaths: int
    consistency_score: float
    match_count: int
    updated_at: datetime

    model_config = {"from_attributes": True}


class LeaderboardResponse(BaseModel):
    """Paginated leaderboard response."""
    region: Optional[str] = None  # None means global
    entries: list[LeaderboardEntry]
    total: int
    page: int
    page_size: int
    last_updated: Optional[datetime] = None
