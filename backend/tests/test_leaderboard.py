"""Tests for leaderboard endpoints."""
import pytest
from httpx import AsyncClient


PLAYER_BASE = {
    "region": "EU",
    "device": "PC",
    "ping": 30,
    "match_duration_seconds": 600,
}


async def _submit(client: AsyncClient, player_id: str, score: int, kills: int, deaths: int, match_idx: int = 0):
    return await client.post("/api/v1/submit-score", json={
        **PLAYER_BASE,
        "player_id": player_id,
        "match_id": f"match_{player_id}_{match_idx}",
        "score": score,
        "kills": kills,
        "deaths": deaths,
    })


@pytest.mark.asyncio
async def test_global_leaderboard_empty(client: AsyncClient):
    response = await client.get("/api/v1/leaderboard")
    assert response.status_code == 200
    data = response.json()
    assert "entries" in data
    assert data["region"] is None


@pytest.mark.asyncio
async def test_global_leaderboard_pagination(client: AsyncClient):
    response = await client.get("/api/v1/leaderboard?page=1&page_size=10")
    assert response.status_code == 200
    data = response.json()
    assert data["page"] == 1
    assert data["page_size"] == 10


@pytest.mark.asyncio
async def test_regional_leaderboard_valid(client: AsyncClient):
    response = await client.get("/api/v1/leaderboard/NA")
    assert response.status_code == 200
    data = response.json()
    assert data["region"] == "NA"


@pytest.mark.asyncio
async def test_regional_leaderboard_invalid_region(client: AsyncClient):
    response = await client.get("/api/v1/leaderboard/INVALID")
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_leaderboard_requires_min_matches(client: AsyncClient):
    """
    Players with fewer than MIN_MATCHES should not appear on the leaderboard.
    The min threshold is 5 (from settings), so submitting 3 matches should not rank.
    """
    for i in range(3):
        await _submit(client, "under_threshold_player", 1000, 10, 2, i)

    response = await client.get("/api/v1/leaderboard")
    assert response.status_code == 200
    data = response.json()
    player_ids = [e["player_id"] for e in data["entries"]]
    assert "under_threshold_player" not in player_ids
