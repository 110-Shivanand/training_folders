"""Pydantic schemas for player data."""
from datetime import datetime
from pydantic import BaseModel, Field


class PlayerCreate(BaseModel):
    player_id: str = Field(..., min_length=3, max_length=64)
    username: str = Field(..., min_length=2, max_length=128)
    region: str
    device: str


class PlayerResponse(BaseModel):
    player_id: str
    username: str
    region: str
    device: str
    mmr: float
    total_matches: int
    total_score: int
    total_kills: int
    total_deaths: int
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}
