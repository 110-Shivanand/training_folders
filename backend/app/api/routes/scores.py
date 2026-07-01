"""Score submission endpoint."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import get_db
from app.schemas.match import MatchSubmitRequest, MatchResponse
from app.services.score_service import ScoreService

router = APIRouter()


@router.post(
    "/submit-score",
    response_model=MatchResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Submit a match score",
    description="Submit a completed match record. Triggers anomaly detection and leaderboard update.",
)
async def submit_score(
    payload: MatchSubmitRequest,
    db: AsyncSession = Depends(get_db),
):
    try:
        service = ScoreService(db)
        match = await service.submit_score(payload)
        return match
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to submit score: {str(e)}",
        )
