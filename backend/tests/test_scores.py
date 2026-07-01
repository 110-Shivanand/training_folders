"""Tests for the score submission endpoint."""
import pytest
from httpx import AsyncClient


VALID_PAYLOAD = {
    "player_id": "player_test_001",
    "match_id": "match_test_abc",
    "region": "NA",
    "device": "PC",
    "ping": 45,
    "score": 3200,
    "kills": 18,
    "deaths": 4,
    "match_duration_seconds": 900,
}


@pytest.mark.asyncio
async def test_submit_score_success(client: AsyncClient):
    response = await client.post("/api/v1/submit-score", json=VALID_PAYLOAD)
    assert response.status_code == 201
    data = response.json()
    assert data["player_id"] == "player_test_001"
    assert data["match_id"] == "match_test_abc"
    assert data["score"] == 3200
    assert data["kills"] == 18
    assert data["deaths"] == 4
    assert "kd_ratio" in data
    assert "score_per_minute" in data
    # KD ratio: 18/4 = 4.5
    assert abs(data["kd_ratio"] - 4.5) < 0.01


@pytest.mark.asyncio
async def test_submit_score_computes_kd_ratio(client: AsyncClient):
    payload = {**VALID_PAYLOAD, "player_id": "player_kd_test", "match_id": "match_kd_001", "kills": 10, "deaths": 0}
    response = await client.post("/api/v1/submit-score", json=payload)
    assert response.status_code == 201
    data = response.json()
    # deaths=0 → kd_ratio uses max(deaths,1) = 10/1 = 10
    assert data["kd_ratio"] == 10.0


@pytest.mark.asyncio
async def test_submit_score_invalid_region(client: AsyncClient):
    payload = {**VALID_PAYLOAD, "region": "INVALID"}
    response = await client.post("/api/v1/submit-score", json=payload)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_submit_score_invalid_device(client: AsyncClient):
    payload = {**VALID_PAYLOAD, "device": "Toaster"}
    response = await client.post("/api/v1/submit-score", json=payload)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_submit_score_negative_score(client: AsyncClient):
    payload = {**VALID_PAYLOAD, "score": -100}
    response = await client.post("/api/v1/submit-score", json=payload)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_submit_score_duplicate_player_upserts(client: AsyncClient):
    """Same player submitting twice should succeed both times."""
    r1 = await client.post("/api/v1/submit-score", json=VALID_PAYLOAD)
    r2 = await client.post("/api/v1/submit-score", json={**VALID_PAYLOAD, "match_id": "match_test_xyz"})
    assert r1.status_code == 201
    assert r2.status_code == 201
