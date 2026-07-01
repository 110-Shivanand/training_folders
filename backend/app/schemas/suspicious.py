"""Pydantic schemas for suspicious player data."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class SuspiciousPlayerEntry(BaseModel):
    """A flagged player entry."""
    player_id: str
    username: str
    region: str
    risk_level: str
    reason: str
    rule_triggered: str
    score_per_minute: Optional[float] = None
    kills: Optional[int] = None
    deaths: Optional[int] = None
    match_duration_seconds: Optional[int] = None
    flag_count: int
    flagged_at: datetime

    model_config = {"from_attributes": True}


class FlaggedPlayersResponse(BaseModel):
    """Response containing all flagged players."""
    total: int
    high_risk: int
    medium_risk: int
    low_risk: int
    players: list[SuspiciousPlayerEntry]
