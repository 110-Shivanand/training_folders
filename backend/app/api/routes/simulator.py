"""Match simulation endpoint."""
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import get_db
from app.schemas.match import SimulateMatchRequest, SimulateMatchResponse
from app.services.simulator_service import SimulatorService

router = APIRouter()


@router.post(
    "/simulate-match",
    response_model=SimulateMatchResponse,
    status_code=status.HTTP_200_OK,
    summary="Simulate match data",
    description=(
        "Generates and submits synthetic match data with realistic player profiles "
        "(casual, average, skilled, pro) plus anomalous profiles to test the system end-to-end."
    ),
)
async def simulate_match(
    payload: SimulateMatchRequest,
    db: AsyncSession = Depends(get_db),
):
    service = SimulatorService(db)
    return await service.simulate(payload)
