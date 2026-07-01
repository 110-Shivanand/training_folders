"""Pydantic schemas for match data."""
from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field, field_validator


VALID_REGIONS = ["NA", "EU", "ASIA", "SA", "OCE", "ME"]
VALID_DEVICES = ["PC", "Console", "Mobile"]


class MatchSubmitRequest(BaseModel):
    """Schema for submitting a match score."""
    player_id: str = Field(..., min_length=3, max_length=64, description="Unique player identifier")
    match_id: str = Field(..., min_length=3, max_length=64, description="Unique match identifier")
    region: str = Field(..., description="Region code: NA, EU, ASIA, SA, OCE, ME")
    device: str = Field(..., description="Device type: PC, Console, Mobile")
    ping: int = Field(..., ge=1, le=2000, description="Player ping in ms")
    score: int = Field(..., ge=0, le=999999, description="Match score")
    kills: int = Field(..., ge=0, le=200, description="Number of kills")
    deaths: int = Field(..., ge=0, le=200, description="Number of deaths")
    match_duration_seconds: int = Field(..., ge=30, le=7200, description="Match duration in seconds")

    @field_validator("region")
    @classmethod
    def validate_region(cls, v: str) -> str:
        v = v.upper()
        if v not in VALID_REGIONS:
            raise ValueError(f"Region must be one of: {VALID_REGIONS}")
        return v

    @field_validator("device")
    @classmethod
    def validate_device(cls, v: str) -> str:
        # Accept any casing — normalise to title case for Console/Mobile, upper for PC
        normalised = {d.lower(): d for d in VALID_DEVICES}
        result = normalised.get(v.lower())
        if result is None:
            raise ValueError(f"Device must be one of: {VALID_DEVICES}")
        return result

    model_config = {
        "json_schema_extra": {
            "example": {
                "player_id": "player_001",
                "match_id": "match_abc123",
                "region": "NA",
                "device": "PC",
                "ping": 45,
                "score": 3200,
                "kills": 18,
                "deaths": 4,
                "match_duration_seconds": 900,
            }
        }
    }


class MatchResponse(BaseModel):
    """Schema for a match record response."""
    id: int
    match_id: str
    player_id: str
    region: str
    device: str
    ping: int
    score: int
    kills: int
    deaths: int
    match_duration_seconds: int
    kd_ratio: float
    score_per_minute: float
    played_at: datetime

    model_config = {"from_attributes": True}


class SimulateMatchRequest(BaseModel):
    """Request to simulate N matches."""
    num_players: int = Field(default=20, ge=2, le=200, description="Number of players to simulate")
    num_matches_per_player: int = Field(default=10, ge=1, le=50, description="Matches per player")
    regions: list[str] = Field(default=["NA", "EU", "ASIA"], description="Regions to distribute players across")


class SimulateMatchResponse(BaseModel):
    """Response from match simulation."""
    total_matches_created: int
    total_players_created: int
    players_flagged: int
    leaderboard_updated: bool
    message: str
