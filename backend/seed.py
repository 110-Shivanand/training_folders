"""
Full seed script — inserts rich dummy data directly into PostgreSQL.

Data inserted:
  - 30  casual players       (low scores, many deaths)
  - 25  average players      (mid scores)
  - 20  skilled players      (high KD, consistent)
  - 15  pro players          (very high scores, low deaths)
  - 5   cheater_spm          (absurd score per minute) → HIGH risk flag
  - 5   cheater_godmode      (40-80 kills, 0 deaths)   → HIGH risk flag
  - 3   cheater_speed        (high score in <2 minutes) → HIGH risk flag
  - 2   medium_spike         (sudden performance spike) → MEDIUM risk flag

Total: ~105 players, ~1200-1800 matches, leaderboard entries, suspicious flags.

Usage:
    python seed.py
"""
import asyncio
import random
import uuid
from datetime import datetime, timezone, timedelta

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from app.core.config import get_settings
from app.models.player import Player
from app.models.match import Match
from app.models.leaderboard import Leaderboard
from app.models.suspicious_player import SuspiciousPlayer
from app.db.base import Base

settings = get_settings()

# ─── helpers ──────────────────────────────────────────────────────────────────

REGIONS = ["NA", "EU", "ASIA", "SA", "OCE"]
DEVICES = ["PC", "Console", "Mobile"]

def rdt(days: int = 30) -> datetime:
    """Random datetime within the last N days."""
    return datetime.now(timezone.utc) - timedelta(minutes=random.randint(0, days * 1440))

def consistency(scores: list) -> float:
    if len(scores) < 2: return 1.0
    m = sum(scores) / len(scores)
    if m == 0: return 1.0
    cv = (sum((s - m) ** 2 for s in scores) / len(scores)) ** 0.5 / m
    return round(max(0.0, 1.0 - cv), 4)

def composite(total_score, avg_kd, total_deaths, cons) -> float:
    return round(
        total_score * 0.5
        + avg_kd * 1000 * 0.3
        + max(0, 500 - total_deaths) * 0.1
        + cons * 500 * 0.1, 4)

def pid(): return f"player_{uuid.uuid4().hex[:10]}"
def mid(): return uuid.uuid4().hex[:12]

# ─── player templates ─────────────────────────────────────────────────────────

TEMPLATES = [
    # (label, count, score_range, kills_range, deaths_range, dur_range, is_cheater, risk, rule, reason)
    ("casual",          30, (100,  700),   (1,  8),  (5, 15), (600, 1800), False, None, None, None),
    ("average",         25, (700, 2000),   (6, 18),  (4, 12), (480, 1200), False, None, None, None),
    ("skilled",         20, (2000,4500),   (14,30),  (2,  9), (400,  900), False, None, None, None),
    ("pro",             15, (4500,8000),   (24,50),  (1,  5), (300,  700), False, None, None, None),
    ("cheater_spm",      5, (18000,35000), (10,20),  (2,  8), (300,  600), True,
        "high",   "high_score_per_minute",  "Score per minute far exceeds normal threshold"),
    ("cheater_godmode",  5, (5000,10000),  (40,80),  (0,  0), (400,  800), True,
        "high",   "godmode_detected",       "Player achieved extreme kills with 0 deaths"),
    ("cheater_speed",    3, (3000, 5000),  (20,40),  (1,  3), (30,   100), True,
        "high",   "short_match_high_score", "High score achieved in very short match duration"),
    ("medium_spike",     2, (2500, 4000),  (15,25),  (3,  8), (400,  900), True,
        "medium", "performance_spike",      "Sudden performance spike vs historical average"),
]

# ─── seed ─────────────────────────────────────────────────────────────────────

async def seed():
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    Session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    # Create tables if they don't exist
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✓ Tables ready")

    async with Session() as db:
        total_players  = 0
        total_matches  = 0
        total_flags    = 0
        total_lb       = 0

        for (label, count, score_r, kills_r, deaths_r, dur_r,
             is_cheater, risk, rule, reason) in TEMPLATES:

            print(f"\n  Inserting {count} × [{label}] players...")

            for _ in range(count):
                region = random.choice(REGIONS)
                device = random.choice(DEVICES)
                player_id = pid()
                n_matches = random.randint(8, 18)

                # Player row
                player = Player(
                    player_id=player_id,
                    username=f"{label}_{player_id[-6:]}",
                    region=region,
                    device=device,
                    mmr=1000.0,
                    total_matches=0,
                    total_score=0,
                    total_kills=0,
                    total_deaths=0,
                    is_active=True,
                )
                db.add(player)

                scores_list = []

                # Match rows
                for _ in range(n_matches):
                    kills    = random.randint(*kills_r)
                    deaths   = random.randint(*deaths_r)
                    score    = random.randint(*score_r)
                    duration = random.randint(*dur_r)
                    ping     = random.randint(10, 250)

                    kd_ratio = kills / max(deaths, 1)
                    dur_min  = duration / 60.0
                    spm      = round(score / max(dur_min, 0.5), 2)

                    db.add(Match(
                        match_id=mid(),
                        player_id=player_id,
                        region=region,
                        device=device,
                        ping=ping,
                        score=score,
                        kills=kills,
                        deaths=deaths,
                        match_duration_seconds=duration,
                        kd_ratio=round(kd_ratio, 2),
                        score_per_minute=spm,
                        played_at=rdt(),
                    ))

                    player.total_matches += 1
                    player.total_score   += score
                    player.total_kills   += kills
                    player.total_deaths  += deaths
                    mmr_d = (kd_ratio * 10) + (spm * 0.5) - 15
                    player.mmr = max(0.0, player.mmr + mmr_d)
                    scores_list.append(score)
                    total_matches += 1

                # Leaderboard row (non-cheater only)
                if not is_cheater and player.total_matches >= 5:
                    avg_kd = player.total_kills / max(player.total_deaths, 1)
                    cons   = consistency(scores_list)
                    comp   = composite(player.total_score, avg_kd, player.total_deaths, cons)
                    db.add(Leaderboard(
                        player_id=player_id,
                        region=region,
                        composite_score=comp,
                        total_score=player.total_score,
                        avg_kd_ratio=round(avg_kd, 4),
                        total_deaths=player.total_deaths,
                        consistency_score=cons,
                        match_count=player.total_matches,
                    ))
                    total_lb += 1

                # Suspicious flag row (cheater / spike profiles)
                if is_cheater:
                    db.add(SuspiciousPlayer(
                        player_id=player_id,
                        match_id=mid(),
                        risk_level=risk,
                        reason=reason,
                        rule_triggered=rule,
                        score_per_minute=round(random.uniform(350, 900), 2),
                        kills=random.randint(*kills_r),
                        deaths=0 if label == "cheater_godmode" else random.randint(1, 4),
                        match_duration_seconds=random.randint(*dur_r),
                        flag_count=random.randint(1, 6),
                        flagged_at=rdt(7),
                    ))
                    total_flags += 1

                total_players += 1

        # Commit everything in one shot
        await db.commit()
        print(f"\n{'='*55}")
        print(f"  ✓ Seed complete!")
        print(f"{'='*55}")
        print(f"  Players inserted      : {total_players}")
        print(f"  Matches inserted      : {total_matches}")
        print(f"  Leaderboard entries   : {total_lb}")
        print(f"  Suspicious flags      : {total_flags}")

    await engine.dispose()

    # ── Verify via API ────────────────────────────────────────────────────────
    print(f"\n  Verifying via API...")
    try:
        import httpx
        with httpx.Client(timeout=10) as client:

            lb = client.get("http://localhost:8000/api/v1/leaderboard?page=1&page_size=8").json()
            print(f"\n  Global Leaderboard — top {len(lb['entries'])} of {lb['total']} ranked players")
            print(f"  {'Rank':<5} {'Username':<28} {'Score':>12} {'K/D':>6} {'Region':<6} {'Matches'}")
            print(f"  {'-'*70}")
            for e in lb["entries"]:
                print(f"  #{e['rank']:<4} {e['username']:<28} "
                      f"{e['composite_score']:>12.1f} "
                      f"{e['avg_kd_ratio']:>6.2f} "
                      f"{e['region']:<6} "
                      f"{e['match_count']}")

            for region in ["NA", "EU", "ASIA"]:
                rl = client.get(f"http://localhost:8000/api/v1/leaderboard/{region}?page_size=3").json()
                print(f"\n  {region} Leaderboard  ({rl['total']} players)")
                for e in rl["entries"]:
                    print(f"    #{e['rank']} {e['username']:<28} score={e['composite_score']:.1f}")

            fp = client.get("http://localhost:8000/api/v1/flagged-players").json()
            print(f"\n  Flagged Players: {fp['total']} total")
            print(f"    🔴 High risk   : {fp['high_risk']}")
            print(f"    🟡 Medium risk : {fp['medium_risk']}")
            print(f"    🟢 Low risk    : {fp['low_risk']}")
            print(f"\n  Sample flags:")
            for p in fp["players"][:6]:
                print(f"    [{p['risk_level'].upper():<6}] {p['username']:<30} — {p['rule_triggered']}")

            mm = client.get("http://localhost:8000/api/v1/matchmaking").json()
            print(f"\n  Matchmaking:")
            print(f"    Players queued   : {mm['total_players_queued']}")
            print(f"    Groups formed    : {mm['total_groups_formed']}")
            print(f"    Unmatched        : {mm['unmatched_players']}")
            if mm["groups"]:
                g = mm["groups"][0]
                print(f"    Sample group     : {g['group_id']} | "
                      f"region={g['region']} | avg_mmr={g['avg_mmr']} | "
                      f"size={g['group_size']}")

    except Exception as e:
        print(f"  API verification skipped: {e}")
        print(f"  (Start the backend with: uvicorn app.main:app --reload)")

    print(f"\n  Open http://localhost:3000 to explore the UI  ✓\n")


if __name__ == "__main__":
    asyncio.run(seed())
