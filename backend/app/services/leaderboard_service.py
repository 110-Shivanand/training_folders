"""Service for building and querying leaderboards using PostgreSQL."""
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc

from app.models.player import Player
from app.models.match import Match
from app.models.leaderboard import Leaderboard
from app.models.suspicious_player import SuspiciousPlayer
from app.core.config import get_settings
from app.core.logging import get_logger

settings = get_settings()
logger = get_logger(__name__)


class LeaderboardService:
    def __init__(self, db: AsyncSession):
        self.db = db

    def _compute_composite_score(
        self,
        total_score: int,
        avg_kd: float,
        total_deaths: int,
        consistency: float,
    ) -> float:
        """
        Composite score formula (higher = better rank):
          - 50% weight on total score
          - 30% weight on KD ratio
          - 10% weight on low deaths (fewer = better)
          - 10% weight on consistency across recent matches
        """
        score_component = total_score * 0.5
        kd_component = avg_kd * 1000 * 0.3
        death_penalty = max(0, 500 - total_deaths) * 0.1
        consistency_component = consistency * 500 * 0.1
        return round(score_component + kd_component + death_penalty + consistency_component, 4)

    async def _compute_consistency(self, player_id: str) -> float:
        """
        Consistency = 1 - (std_dev / mean) of recent match scores.
        Returns a value between 0 and 1 (1 = perfectly consistent).
        """
        result = await self.db.execute(
            select(Match.score)
            .where(Match.player_id == player_id)
            .order_by(desc(Match.played_at))
            .limit(settings.LEADERBOARD_RECENT_MATCH_COUNT)
        )
        scores = [row[0] for row in result.fetchall()]

        if len(scores) < 2:
            return 1.0

        mean = sum(scores) / len(scores)
        if mean == 0:
            return 1.0

        variance = sum((s - mean) ** 2 for s in scores) / len(scores)
        std_dev = variance ** 0.5
        cv = std_dev / mean
        return round(max(0.0, 1.0 - cv), 4)

    async def update_player_score(self, player: Player) -> None:
        """Recompute and persist a player's leaderboard entry in PostgreSQL."""
        if player.total_matches < settings.LEADERBOARD_MIN_MATCHES:
            return

        # Exclude high-risk flagged players from leaderboard
        suspicious_result = await self.db.execute(
            select(SuspiciousPlayer)
            .where(SuspiciousPlayer.player_id == player.player_id)
            .where(SuspiciousPlayer.risk_level == "high")
        )
        if suspicious_result.scalar_one_or_none():
            logger.info("leaderboard_skip_suspicious", player_id=player.player_id)
            return

        avg_kd = player.total_kills / max(player.total_deaths, 1)
        consistency = await self._compute_consistency(player.player_id)
        composite = self._compute_composite_score(
            player.total_score, avg_kd, player.total_deaths, consistency
        )

        # Upsert leaderboard record
        result = await self.db.execute(
            select(Leaderboard).where(Leaderboard.player_id == player.player_id)
        )
        entry = result.scalar_one_or_none()

        if entry is None:
            entry = Leaderboard(player_id=player.player_id, region=player.region)
            self.db.add(entry)

        entry.composite_score = composite
        entry.total_score = player.total_score
        entry.avg_kd_ratio = round(avg_kd, 4)
        entry.total_deaths = player.total_deaths
        entry.consistency_score = consistency
        entry.match_count = player.total_matches
        entry.region = player.region
        await self.db.flush()

    async def get_global_leaderboard(self, page: int = 1, page_size: int = 50) -> dict:
        return await self._get_leaderboard(None, page, page_size)

    async def get_regional_leaderboard(
        self, region: str, page: int = 1, page_size: int = 50
    ) -> dict:
        return await self._get_leaderboard(region, page, page_size)

    async def _get_leaderboard(
        self, region: Optional[str], page: int, page_size: int
    ) -> dict:
        offset = (page - 1) * page_size

        query = (
            select(Leaderboard, Player)
            .join(Player, Leaderboard.player_id == Player.player_id)
            .order_by(
                desc(Leaderboard.composite_score),
                desc(Leaderboard.avg_kd_ratio),
                Leaderboard.total_deaths,          # fewer deaths wins ties
                desc(Leaderboard.consistency_score),
            )
        )
        count_query = select(func.count(Leaderboard.id))

        if region:
            query = query.where(Leaderboard.region == region)
            count_query = count_query.where(Leaderboard.region == region)

        total_result = await self.db.execute(count_query)
        total = total_result.scalar_one()

        result = await self.db.execute(query.offset(offset).limit(page_size))
        rows = result.fetchall()

        entries = []
        for idx, (lb, player) in enumerate(rows):
            entries.append({
                "rank": offset + idx + 1,
                "player_id": lb.player_id,
                "username": player.username,
                "region": lb.region,
                "composite_score": lb.composite_score,
                "total_score": lb.total_score,
                "avg_kd_ratio": lb.avg_kd_ratio,
                "total_deaths": lb.total_deaths,
                "consistency_score": lb.consistency_score,
                "match_count": lb.match_count,
                "updated_at": lb.updated_at,
            })

        return {
            "region": region,
            "entries": entries,
            "total": total,
            "page": page,
            "page_size": page_size,
        }
