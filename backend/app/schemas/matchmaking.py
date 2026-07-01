"""Pydantic schemas for matchmaking."""
from pydantic import BaseModel, Field


class MatchmakingPlayer(BaseModel):
    """A player in a matchmaking group."""
    player_id: str
    username: str
    region: str
    device: str
    mmr: float
    ping: int
    is_suspicious: bool = False


class MatchmakingGroup(BaseModel):
    """A group of matched players."""
    group_id: str
    region: str
    avg_mmr: float
    mmr_range: float
    avg_ping: float
    device_distribution: dict[str, int]
    players: list[MatchmakingPlayer]
    group_size: int
    is_mixed_region: bool


class MatchmakingResponse(BaseModel):
    """Response from matchmaking endpoint."""
    total_players_queued: int
    total_groups_formed: int
    unmatched_players: int
    groups: list[MatchmakingGroup]
