"""Service for submitting and processing match scores."""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.player import Player
from app.models.match import Match
from app.schemas.match import MatchSubmitRequest
from app.services.anomaly_service import AnomalyService
from app.services.leaderboard_service import LeaderboardService
from app.core.logging import get_logger

logger = get_logger(__name__)


class ScoreService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.anomaly_service = AnomalyService(db)
        self.leaderboard_service = LeaderboardService(db)

    async def submit_score(self, data: MatchSubmitRequest) -> Match:
        """
        Process a match score submission:
        1. Upsert the player
        2. Store the match record
        3. Run anomaly detection
        4. Update leaderboard
        """
        player = await self._upsert_player(data)

        kd_ratio = data.kills / max(data.deaths, 1)
        duration_minutes = data.match_duration_seconds / 60.0
        score_per_minute = data.score / max(duration_minutes, 0.5)

        match = Match(
            match_id=data.match_id,
            player_id=data.player_id,
            region=data.region,
            device=data.device,
            ping=data.ping,
            score=data.score,
            kills=data.kills,
            deaths=data.deaths,
            match_duration_seconds=data.match_duration_seconds,
            kd_ratio=round(kd_ratio, 2),
            score_per_minute=round(score_per_minute, 2),
        )
        self.db.add(match)

        player.total_matches += 1
        player.total_score += data.score
        player.total_kills += data.kills
        player.total_deaths += data.deaths

        # Simple ELO-like MMR delta
        mmr_delta = (kd_ratio * 10) + (score_per_minute * 0.5) - 15
        player.mmr = max(0.0, player.mmr + mmr_delta)

        await self.db.flush()

        logger.info("match_submitted", player_id=data.player_id,
                    match_id=data.match_id, score=data.score)

        await self.anomaly_service.analyze_match(match, player)
        await self.leaderboard_service.update_player_score(player)

        return match

    async def _upsert_player(self, data: MatchSubmitRequest) -> Player:
        result = await self.db.execute(
            select(Player).where(Player.player_id == data.player_id)
        )
        player = result.scalar_one_or_none()

        if player is None:
            player = Player(
                player_id=data.player_id,
                username=data.player_id,
                region=data.region,
                device=data.device,
            )
            self.db.add(player)
            await self.db.flush()
            logger.info("player_created", player_id=data.player_id)

        return player
