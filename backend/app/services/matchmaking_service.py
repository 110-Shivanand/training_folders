"""Matchmaking service: groups players by region, MMR, ping, and device."""
import uuid
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.player import Player
from app.models.suspicious_player import SuspiciousPlayer
from app.core.config import get_settings
from app.core.logging import get_logger

settings = get_settings()
logger = get_logger(__name__)


class MatchmakingService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def run_matchmaking(
        self,
        region: Optional[str] = None,
        exclude_suspicious: bool = True,
    ) -> dict:
        """
        Build matchmaking groups from active players.

        Algorithm:
        1. Fetch eligible players (active, min matches, optional region filter)
        2. Optionally exclude high-risk flagged players
        3. Sort by MMR within each region
        4. Group consecutive players within MMR_RANGE into groups of MATCHMAKING_GROUP_SIZE
        5. Cross-region fill for leftovers
        """
        players = await self._fetch_eligible_players(region, exclude_suspicious)

        if not players:
            return {
                "total_players_queued": 0,
                "total_groups_formed": 0,
                "unmatched_players": 0,
                "groups": [],
            }

        regional_pools: dict[str, list[dict]] = {}
        for p in players:
            regional_pools.setdefault(p["region"], []).append(p)

        for r in regional_pools:
            regional_pools[r].sort(key=lambda x: x["mmr"])

        groups = []
        leftover: list[dict] = []

        for region_code, pool in regional_pools.items():
            region_groups, region_leftover = self._form_groups(pool, region_code, same_region=True)
            groups.extend(region_groups)
            leftover.extend(region_leftover)

        if leftover:
            leftover.sort(key=lambda x: x["mmr"])
            cross_groups, unmatched = self._form_groups(leftover, "MIXED", same_region=False)
            groups.extend(cross_groups)
            leftover = unmatched

        return {
            "total_players_queued": len(players),
            "total_groups_formed": len(groups),
            "unmatched_players": len(leftover),
            "groups": groups,
        }

    def _form_groups(
        self, pool: list[dict], region_code: str, same_region: bool
    ) -> tuple[list[dict], list[dict]]:
        groups = []
        used = set()
        size = settings.MATCHMAKING_GROUP_SIZE

        for i in range(len(pool)):
            if i in used:
                continue
            anchor = pool[i]
            group_players = [anchor]
            used.add(i)

            for j in range(i + 1, len(pool)):
                if j in used:
                    continue
                candidate = pool[j]
                if abs(candidate["mmr"] - anchor["mmr"]) > settings.MATCHMAKING_MMR_RANGE:
                    break
                if abs(candidate.get("ping", 0) - anchor.get("ping", 0)) > settings.MATCHMAKING_PING_THRESHOLD:
                    continue
                group_players.append(candidate)
                used.add(j)
                if len(group_players) >= size:
                    break

            if len(group_players) >= max(2, size // 2):
                groups.append(self._build_group(group_players, region_code, same_region))

        leftover = [pool[i] for i in range(len(pool)) if i not in used]
        return groups, leftover

    def _build_group(self, players: list[dict], region_code: str, same_region: bool) -> dict:
        avg_mmr = sum(p["mmr"] for p in players) / len(players)
        mmr_values = [p["mmr"] for p in players]
        avg_ping = sum(p.get("ping", 50) for p in players) / len(players)
        device_distribution: dict[str, int] = {}
        for p in players:
            dev = p.get("device", "Unknown")
            device_distribution[dev] = device_distribution.get(dev, 0) + 1
        regions = {p["region"] for p in players}
        return {
            "group_id": str(uuid.uuid4())[:8],
            "region": region_code,
            "avg_mmr": round(avg_mmr, 2),
            "mmr_range": round(max(mmr_values) - min(mmr_values), 2),
            "avg_ping": round(avg_ping, 2),
            "device_distribution": device_distribution,
            "players": players,
            "group_size": len(players),
            "is_mixed_region": len(regions) > 1,
        }

    async def _fetch_eligible_players(
        self, region: Optional[str], exclude_suspicious: bool
    ) -> list[dict]:
        query = select(Player).where(
            Player.is_active == True,
            Player.total_matches >= settings.LEADERBOARD_MIN_MATCHES,
        )
        if region:
            query = query.where(Player.region == region.upper())
        if exclude_suspicious:
            subq = (
                select(SuspiciousPlayer.player_id)
                .where(SuspiciousPlayer.risk_level == "high")
                .scalar_subquery()
            )
            query = query.where(Player.player_id.not_in(subq))

        result = await self.db.execute(query)
        db_players = result.scalars().all()

        return [
            {
                "player_id": p.player_id,
                "username": p.username,
                "region": p.region,
                "device": p.device,
                "mmr": p.mmr,
                "ping": 50,
                "is_suspicious": False,
            }
            for p in db_players
        ]
