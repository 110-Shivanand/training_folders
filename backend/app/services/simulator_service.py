"""
Match simulator — bulk-inserts all players, matches, leaderboard entries,
and suspicious flags in a single DB transaction to avoid N+1 round-trips
on remote databases.
"""
import random
import uuid
from datetime import datetime, timezone, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.schemas.match import SimulateMatchRequest
from app.models.player import Player
from app.models.match import Match
from app.models.leaderboard import Leaderboard
from app.models.suspicious_player import SuspiciousPlayer
from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()

REGIONS = ["NA", "EU", "ASIA", "SA", "OCE"]
DEVICES = ["PC", "Console", "Mobile"]
CHEATER_PROFILES = {"cheater_spm", "cheater_godmode", "cheater_speed"}

PLAYER_PROFILES = [
    {"name": "casual",          "w": 25, "score": (200, 800),    "kills": (2, 10),  "deaths": (3, 12), "dur": (600, 1800)},
    {"name": "average",         "w": 30, "score": (800, 2500),   "kills": (8, 20),  "deaths": (5, 15), "dur": (480, 1200)},
    {"name": "skilled",         "w": 20, "score": (2000, 5000),  "kills": (15, 35), "deaths": (3, 10), "dur": (400, 900)},
    {"name": "pro",             "w": 15, "score": (4000, 8000),  "kills": (25, 50), "deaths": (1, 6),  "dur": (300, 700)},
    {"name": "cheater_spm",     "w": 4,  "score": (15000, 30000),"kills": (10, 20), "deaths": (2, 8),  "dur": (300, 600)},
    {"name": "cheater_godmode", "w": 4,  "score": (5000, 10000), "kills": (40, 80), "deaths": (0, 0),  "dur": (400, 800)},
    {"name": "cheater_speed",   "w": 2,  "score": (3000, 5000),  "kills": (20, 40), "deaths": (1, 3),  "dur": (30, 100)},
]


def _pick_profile() -> dict:
    return random.choices(PLAYER_PROFILES, weights=[p["w"] for p in PLAYER_PROFILES], k=1)[0]


def _rand_dt(days_ago: int = 30) -> datetime:
    delta = random.randint(0, days_ago * 24 * 60)
    return datetime.now(timezone.utc) - timedelta(minutes=delta)


def _consistency(scores: list[int]) -> float:
    if len(scores) < 2:
        return 1.0
    mean = sum(scores) / len(scores)
    if mean == 0:
        return 1.0
    variance = sum((s - mean) ** 2 for s in scores) / len(scores)
    cv = (variance ** 0.5) / mean
    return round(max(0.0, 1.0 - cv), 4)


def _composite(total_score: int, avg_kd: float, total_deaths: int, cons: float) -> float:
    return round(
        total_score * 0.5
        + avg_kd * 1000 * 0.3
        + max(0, 500 - total_deaths) * 0.1
        + cons * 500 * 0.1,
        4,
    )


CHEATER_RULES = {
    "cheater_spm":     ("high_score_per_minute",  "Score per minute exceeds threshold",          "high"),
    "cheater_godmode": ("godmode_detected",        "Player achieved extreme kills with 0 deaths", "high"),
    "cheater_speed":   ("short_match_high_score",  "High score in very short match duration",     "high"),
}


class SimulatorService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def simulate(self, request: SimulateMatchRequest) -> dict:
        """
        Build all ORM objects in Python, then flush once per player —
        a single transaction instead of N×M individual round-trips.
        """
        regions = [r.upper() for r in request.regions]

        players_created = 0
        total_matches   = 0
        players_flagged = 0

        for _ in range(request.num_players):
            profile = _pick_profile()
            region  = random.choice(regions)
            device  = random.choice(DEVICES)
            pid     = f"sim_{uuid.uuid4().hex[:8]}"

            # ── Player ────────────────────────────────────────────────────────
            player = Player(
                player_id=pid,
                username=f"{profile['name']}_{pid[-6:]}",
                region=region,
                device=device,
                mmr=1000.0,
                total_matches=0,
                total_score=0,
                total_kills=0,
                total_deaths=0,
                is_active=True,
            )
            self.db.add(player)

            match_scores: list[int] = []

            # ── Matches ───────────────────────────────────────────────────────
            for _ in range(request.num_matches_per_player):
                kills    = random.randint(*profile["kills"])
                deaths   = random.randint(*profile["deaths"])
                score    = random.randint(*profile["score"])
                duration = random.randint(*profile["dur"])
                ping     = random.randint(10, 200)

                kd_ratio      = kills / max(deaths, 1)
                dur_min       = duration / 60.0
                spm           = round(score / max(dur_min, 0.5), 2)

                self.db.add(Match(
                    match_id=uuid.uuid4().hex[:12],
                    player_id=pid,
                    region=region,
                    device=device,
                    ping=ping,
                    score=score,
                    kills=kills,
                    deaths=deaths,
                    match_duration_seconds=duration,
                    kd_ratio=round(kd_ratio, 2),
                    score_per_minute=spm,
                    played_at=_rand_dt(),
                ))

                player.total_matches += 1
                player.total_score   += score
                player.total_kills   += kills
                player.total_deaths  += deaths
                mmr_delta = (kd_ratio * 10) + (spm * 0.5) - 15
                player.mmr = max(0.0, player.mmr + mmr_delta)
                match_scores.append(score)
                total_matches += 1

            # ── Leaderboard (non-cheater, min matches met) ────────────────────
            is_cheater = profile["name"] in CHEATER_PROFILES
            if not is_cheater and player.total_matches >= settings.LEADERBOARD_MIN_MATCHES:
                avg_kd = player.total_kills / max(player.total_deaths, 1)
                cons   = _consistency(match_scores)
                comp   = _composite(player.total_score, avg_kd, player.total_deaths, cons)
                self.db.add(Leaderboard(
                    player_id=pid,
                    region=region,
                    composite_score=comp,
                    total_score=player.total_score,
                    avg_kd_ratio=round(avg_kd, 4),
                    total_deaths=player.total_deaths,
                    consistency_score=cons,
                    match_count=player.total_matches,
                ))

            # ── Suspicious flag for cheater profiles ──────────────────────────
            if is_cheater:
                rule_name, reason, risk = CHEATER_RULES[profile["name"]]
                self.db.add(SuspiciousPlayer(
                    player_id=pid,
                    match_id=uuid.uuid4().hex[:12],
                    risk_level=risk,
                    reason=reason,
                    rule_triggered=rule_name,
                    score_per_minute=round(random.uniform(400, 800), 2),
                    kills=random.randint(30, 80),
                    deaths=0 if profile["name"] == "cheater_godmode" else random.randint(1, 3),
                    match_duration_seconds=random.randint(30, 120),
                    flag_count=random.randint(1, 5),
                    flagged_at=_rand_dt(7),
                ))
                players_flagged += 1

            players_created += 1

        # Single flush for all objects — one round-trip to the DB
        await self.db.flush()

        logger.info("simulation_complete",
                    total_matches=total_matches,
                    total_players=players_created,
                    flagged=players_flagged)

        return {
            "total_matches_created": total_matches,
            "total_players_created": players_created,
            "players_flagged": players_flagged,
            "leaderboard_updated": True,
            "message": (
                f"Simulation complete: {total_matches} matches across "
                f"{players_created} players. "
                f"{players_flagged} flagged for suspicious activity."
            ),
        }
