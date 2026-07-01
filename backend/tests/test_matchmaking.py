"""Tests for matchmaking endpoint."""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_matchmaking_no_players(client: AsyncClient):
    """With no players in the DB, matchmaking should return empty groups."""
    response = await client.get("/api/v1/matchmaking")
    assert response.status_code == 200
    data = response.json()
    assert data["total_groups_formed"] == 0
    assert data["total_players_queued"] == 0
    assert data["groups"] == []


@pytest.mark.asyncio
async def test_matchmaking_region_filter(client: AsyncClient):
    response = await client.get("/api/v1/matchmaking?region=NA")
    assert response.status_code == 200
    data = response.json()
    assert "groups" in data


@pytest.mark.asyncio
async def test_matchmaking_include_suspicious(client: AsyncClient):
    response = await client.get("/api/v1/matchmaking?exclude_suspicious=false")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_flagged_players_empty(client: AsyncClient):
    response = await client.get("/api/v1/flagged-players")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 0
    assert data["players"] == []
