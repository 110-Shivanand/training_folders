"""Flagged players endpoint."""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import get_db
from app.schemas.suspicious import FlaggedPlayersResponse
from app.services.anomaly_service import AnomalyService

router = APIRouter()


@router.get(
    "/flagged-players",
    response_model=FlaggedPlayersResponse,
    summary="Get suspicious/flagged players",
    description=(
        "Returns all flagged players with risk levels (low/medium/high) and reasons. "
        "Players are NOT automatically banned — this is for review only."
    ),
)
async def get_flagged_players(
    db: AsyncSession = Depends(get_db),
):
    service = AnomalyService(db)
    return await service.get_flagged_players()
