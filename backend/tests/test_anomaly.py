"""Tests for anomaly detection rules."""
import pytest
from unittest.mock import AsyncMock, MagicMock
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.anomaly_service import AnomalyService
from app.models.match import Match
from app.models.player import Player
from app.core.config import get_settings

settings = get_settings()


def make_player(player_id: str = "p1") -> Player:
    p = Player()
    p.player_id = player_id
    p.username = player_id
    p.region = "NA"
    p.device = "PC"
    p.mmr = 1000.0
    p.total_matches = 10
    p.total_score = 10000
    p.total_kills = 100
    p.total_deaths = 50
    p.is_active = True
    return p


def make_match(
    player_id: str = "p1",
    score: int = 1000,
    kills: int = 10,
    deaths: int = 5,
    duration: int = 600,
    spm: float = 100.0,
) -> Match:
    m = Match()
    m.id = 1
    m.match_id = "m1"
    m.player_id = player_id
    m.region = "NA"
    m.device = "PC"
    m.ping = 50
    m.score = score
    m.kills = kills
    m.deaths = deaths
    m.match_duration_seconds = duration
    m.kd_ratio = kills / max(deaths, 1)
    m.score_per_minute = spm
    return m


@pytest.fixture
def mock_db():
    db = AsyncMock(spec=AsyncSession)
    result_mock = MagicMock()
    result_mock.scalar_one_or_none = MagicMock(return_value=None)
    result_mock.scalar_one = MagicMock(return_value=0)
    db.execute = AsyncMock(return_value=result_mock)
    db.add = MagicMock()
    db.flush = AsyncMock()
    return db


@pytest.mark.asyncio
async def test_no_flag_for_normal_match(mock_db):
    service = AnomalyService(mock_db)
    flag = await service.analyze_match(make_match(spm=100.0), make_player())
    assert flag is None


@pytest.mark.asyncio
async def test_high_spm_triggers_high_risk(mock_db):
    service = AnomalyService(mock_db)
    # SPM >= 500 → high risk
    flag = await service.analyze_match(make_match(score=50000, duration=60, spm=600.0), make_player())
    assert flag is not None
    assert flag.risk_level == "high"
    assert flag.rule_triggered == "high_score_per_minute"


@pytest.mark.asyncio
async def test_godmode_kills_no_deaths(mock_db):
    service = AnomalyService(mock_db)
    flag = await service.analyze_match(make_match(kills=40, deaths=0, spm=200.0), make_player())
    assert flag is not None
    assert flag.risk_level == "high"
    assert flag.rule_triggered == "godmode_detected"


@pytest.mark.asyncio
async def test_short_match_high_score(mock_db):
    service = AnomalyService(mock_db)
    # duration=60s < 120 threshold, score=1000 >= 800 threshold
    flag = await service.analyze_match(make_match(score=1000, duration=60, spm=1000.0), make_player())
    assert flag is not None
    assert flag.rule_triggered in ("short_match_high_score", "high_score_per_minute")


@pytest.mark.asyncio
async def test_health_endpoint(client):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
