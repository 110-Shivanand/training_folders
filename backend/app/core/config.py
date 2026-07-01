"""Application configuration using pydantic-settings."""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # Application
    APP_NAME: str = "Game Ops System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    API_PREFIX: str = "/api/v1"

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://gameops:gameops@localhost:5432/gameops"
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20

    # Leaderboard
    LEADERBOARD_MIN_MATCHES: int = 5
    LEADERBOARD_RECENT_MATCH_COUNT: int = 10

    # Anomaly detection thresholds
    ANOMALY_SCORE_PER_MINUTE_HIGH: float = 500.0
    ANOMALY_SCORE_PER_MINUTE_MEDIUM: float = 300.0
    ANOMALY_ZERO_DEATHS_KILLS_THRESHOLD: int = 30
    ANOMALY_SHORT_MATCH_SECONDS: int = 120
    ANOMALY_SHORT_MATCH_MIN_SCORE: int = 800
    ANOMALY_SPIKE_MULTIPLIER: float = 3.0
    ANOMALY_REPEATED_COUNT: int = 3

    # Matchmaking
    MATCHMAKING_MMR_RANGE: int = 200
    MATCHMAKING_PING_THRESHOLD: int = 100
    MATCHMAKING_GROUP_SIZE: int = 10


@lru_cache()
def get_settings() -> Settings:
    return Settings()
