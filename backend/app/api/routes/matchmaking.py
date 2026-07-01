"""Matchmaking endpoint."""
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import get_db
from app.schemas.matchmaking import MatchmakingResponse
from app.services.matchmaking_service import MatchmakingService

router = APIRouter()


@router.get(
    "/matchmaking",
    response_model=MatchmakingResponse,
    summary="Get matchmaking groups",
    description=(
        "Groups active players into balanced teams based on region, MMR, ping, "
        "and device type. High-risk suspicious players are excluded by default."
    ),
)
async def get_matchmaking(
    region: Optional[str] = Query(default=None, description="Filter by region (optional)"),
    exclude_suspicious: bool = Query(default=True, description="Exclude high-risk flagged players"),
    db: AsyncSession = Depends(get_db),
):
    service = MatchmakingService(db)
    return await service.run_matchmaking(
        region=region,
        exclude_suspicious=exclude_suspicious,
    )
