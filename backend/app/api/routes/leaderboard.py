"""Leaderboard endpoints."""
from fastapi import APIRouter, Depends, Query, Path, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import get_db
from app.schemas.leaderboard import LeaderboardResponse
from app.services.leaderboard_service import LeaderboardService

router = APIRouter()

VALID_REGIONS = ["NA", "EU", "ASIA", "SA", "OCE", "ME"]


@router.get(
    "/leaderboard",
    response_model=LeaderboardResponse,
    summary="Global leaderboard",
    description=(
        "Returns the global leaderboard ranked by composite score "
        "(weighted: score 50%, K/D 30%, deaths 10%, consistency 10%). "
        "Suspicious (high-risk) players are excluded. "
        "Minimum match threshold applies."
    ),
)
async def get_global_leaderboard(
    page: int = Query(default=1, ge=1, description="Page number"),
    page_size: int = Query(default=50, ge=1, le=200, description="Results per page"),
    db: AsyncSession = Depends(get_db),
):
    service = LeaderboardService(db)
    return await service.get_global_leaderboard(page=page, page_size=page_size)


@router.get(
    "/leaderboard/{region}",
    response_model=LeaderboardResponse,
    summary="Regional leaderboard",
    description="Returns leaderboard filtered to a specific region: NA, EU, ASIA, SA, OCE, ME.",
)
async def get_regional_leaderboard(
    region: str = Path(..., description="Region code: NA, EU, ASIA, SA, OCE, ME"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    region = region.upper()
    if region not in VALID_REGIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid region. Must be one of: {VALID_REGIONS}",
        )
    service = LeaderboardService(db)
    return await service.get_regional_leaderboard(region=region, page=page, page_size=page_size)
