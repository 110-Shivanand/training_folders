"""Rule-based anomaly detection service for suspicious player flagging."""
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc

from app.models.match import Match
from app.models.player import Player
from app.models.suspicious_player import SuspiciousPlayer
from app.core.config import get_settings
from app.core.logging import get_logger

settings = get_settings()
logger = get_logger(__name__)

RISK_HIGH = "high"
RISK_MEDIUM = "medium"
RISK_LOW = "low"


class AnomalyRule:
    def __init__(self, name: str, reason: str, risk_level: str):
        self.name = name
        self.reason = reason
        self.risk_level = risk_level


class AnomalyService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_match(self, match: Match, player: Player) -> Optional[SuspiciousPlayer]:
        """Run all anomaly rules against a submitted match. Returns a flag record or None."""
        flags: list[tuple[AnomalyRule, dict]] = []

        # Rule 1: Extremely high score per minute
        if match.score_per_minute >= settings.ANOMALY_SCORE_PER_MINUTE_HIGH:
            flags.append((
                AnomalyRule(
                    "high_score_per_minute",
                    f"Score per minute ({match.score_per_minute:.1f}) exceeds threshold ({settings.ANOMALY_SCORE_PER_MINUTE_HIGH})",
                    RISK_HIGH,
                ),
                {"score_per_minute": match.score_per_minute},
            ))
        elif match.score_per_minute >= settings.ANOMALY_SCORE_PER_MINUTE_MEDIUM:
            flags.append((
                AnomalyRule(
                    "elevated_score_per_minute",
                    f"Score per minute ({match.score_per_minute:.1f}) is elevated",
                    RISK_MEDIUM,
                ),
                {"score_per_minute": match.score_per_minute},
            ))

        # Rule 2: High kills with zero deaths
        if match.deaths == 0 and match.kills >= settings.ANOMALY_ZERO_DEATHS_KILLS_THRESHOLD:
            flags.append((
                AnomalyRule(
                    "godmode_detected",
                    f"Player achieved {match.kills} kills with 0 deaths",
                    RISK_HIGH,
                ),
                {"kills": match.kills, "deaths": 0},
            ))

        # Rule 3: Short match with very high score
        if (
            match.match_duration_seconds <= settings.ANOMALY_SHORT_MATCH_SECONDS
            and match.score >= settings.ANOMALY_SHORT_MATCH_MIN_SCORE
        ):
            flags.append((
                AnomalyRule(
                    "short_match_high_score",
                    f"Score {match.score} in only {match.match_duration_seconds}s",
                    RISK_HIGH,
                ),
                {
                    "score_per_minute": match.score_per_minute,
                    "match_duration_seconds": match.match_duration_seconds,
                },
            ))

        # Rule 4: Sudden performance spike vs historical average
        if await self._check_performance_spike(match, player):
            flags.append((
                AnomalyRule(
                    "performance_spike",
                    "Sudden performance spike compared to player's historical average",
                    RISK_MEDIUM,
                ),
                {"score_per_minute": match.score_per_minute},
            ))

        if not flags:
            return None

        # Pick highest-risk flag
        severity = {RISK_HIGH: 3, RISK_MEDIUM: 2, RISK_LOW: 1}
        flags.sort(key=lambda x: severity.get(x[0].risk_level, 0), reverse=True)
        primary_rule, extra = flags[0]

        # Rule 5: Escalate on repeated offences
        prior_count = await self._count_prior_flags(player.player_id)
        if prior_count >= settings.ANOMALY_REPEATED_COUNT and primary_rule.risk_level != RISK_HIGH:
            primary_rule.risk_level = RISK_HIGH
            primary_rule.reason += f" (repeated: {prior_count} prior flags)"

        flag_record = await self._upsert_flag(match, player, primary_rule, extra)

        logger.warning("player_flagged", player_id=player.player_id,
                       risk_level=primary_rule.risk_level, rule=primary_rule.name)
        return flag_record

    async def _check_performance_spike(self, match: Match, player: Player) -> bool:
        """Check if current match SPM is a spike vs the player's last 10 matches.
        Returns False if the player has no prior matches (avoids expensive query)."""
        if player.total_matches <= 1:
            return False
        # Subquery: fetch up to 10 recent SPM values, then average them
        subq = (
            select(Match.score_per_minute)
            .where(Match.player_id == player.player_id)
            .where(Match.id != match.id)
            .order_by(desc(Match.played_at))
            .limit(10)
            .subquery()
        )
        result = await self.db.execute(
            select(func.avg(subq.c.score_per_minute))
        )
        avg_spm = result.scalar_one_or_none()
        if avg_spm and avg_spm > 0:
            return match.score_per_minute >= avg_spm * settings.ANOMALY_SPIKE_MULTIPLIER
        return False

    async def _count_prior_flags(self, player_id: str) -> int:
        result = await self.db.execute(
            select(func.count(SuspiciousPlayer.id))
            .where(SuspiciousPlayer.player_id == player_id)
        )
        return result.scalar_one() or 0

    async def _upsert_flag(
        self, match: Match, player: Player, rule: AnomalyRule, extra: dict
    ) -> SuspiciousPlayer:
        result = await self.db.execute(
            select(SuspiciousPlayer)
            .where(SuspiciousPlayer.player_id == player.player_id)
            .where(SuspiciousPlayer.rule_triggered == rule.name)
        )
        existing = result.scalar_one_or_none()

        if existing:
            existing.flag_count += 1
            existing.risk_level = rule.risk_level
            existing.reason = rule.reason
            existing.match_id = match.match_id
            if "score_per_minute" in extra:
                existing.score_per_minute = extra["score_per_minute"]
            await self.db.flush()
            return existing

        flag = SuspiciousPlayer(
            player_id=player.player_id,
            match_id=match.match_id,
            risk_level=rule.risk_level,
            reason=rule.reason,
            rule_triggered=rule.name,
            score_per_minute=extra.get("score_per_minute"),
            kills=extra.get("kills", match.kills),
            deaths=extra.get("deaths", match.deaths),
            match_duration_seconds=extra.get(
                "match_duration_seconds", match.match_duration_seconds
            ),
        )
        self.db.add(flag)
        await self.db.flush()
        return flag

    async def get_flagged_players(self) -> dict:
        from sqlalchemy import case as sa_case

        risk_order = sa_case(
            (SuspiciousPlayer.risk_level == RISK_HIGH,   3),
            (SuspiciousPlayer.risk_level == RISK_MEDIUM, 2),
            (SuspiciousPlayer.risk_level == RISK_LOW,    1),
            else_=0,
        )

        result = await self.db.execute(
            select(SuspiciousPlayer, Player)
            .join(Player, SuspiciousPlayer.player_id == Player.player_id)
            .order_by(desc(risk_order), desc(SuspiciousPlayer.flagged_at))
        )
        rows = result.fetchall()

        players = []
        counts = {RISK_HIGH: 0, RISK_MEDIUM: 0, RISK_LOW: 0}

        for sp, player in rows:
            level = sp.risk_level if sp.risk_level in counts else RISK_LOW
            counts[level] += 1
            players.append({
                "player_id": sp.player_id,
                "username": player.username,
                "region": player.region,
                "risk_level": sp.risk_level,
                "reason": sp.reason,
                "rule_triggered": sp.rule_triggered,
                "score_per_minute": sp.score_per_minute,
                "kills": sp.kills,
                "deaths": sp.deaths,
                "match_duration_seconds": sp.match_duration_seconds,
                "flag_count": sp.flag_count,
                "flagged_at": sp.flagged_at,
            })

        return {
            "total": len(players),
            "high_risk": counts[RISK_HIGH],
            "medium_risk": counts[RISK_MEDIUM],
            "low_risk": counts[RISK_LOW],
            "players": players,
        }
