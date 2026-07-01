"""
Game Ops System — FastAPI Application Entry Point
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.core.logging import configure_logging, get_logger
from app.db.base import create_tables
from app.api.routes import scores, leaderboard, suspicious, matchmaking, simulator, health
from app.utils.metrics import MetricsMiddleware

settings = get_settings()
configure_logging(debug=settings.DEBUG)
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown lifecycle events."""
    logger.info("startup", app=settings.APP_NAME, version=settings.APP_VERSION)
    await create_tables()
    yield
    logger.info("shutdown")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "## Game Ops System\n\n"
        "A cloud-native backend for processing multiplayer match data.\n\n"
        "### Features\n"
        "- **Leaderboards** — fair global and regional rankings backed by PostgreSQL\n"
        "- **Anomaly Detection** — rule-based suspicious player flagging with risk levels\n"
        "- **Matchmaking** — MMR/region/ping/device-aware player grouping\n"
        "- **Match Simulator** — generates realistic test data including anomalous profiles\n"
        "- **Observability** — `/health`, `/ready`, `/metrics` endpoints\n"
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ── Middleware ────────────────────────────────────────────────────────────────
app.add_middleware(MetricsMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
PREFIX = settings.API_PREFIX

app.include_router(health.router, tags=["Observability"])
app.include_router(scores.router, prefix=PREFIX, tags=["Scores"])
app.include_router(leaderboard.router, prefix=PREFIX, tags=["Leaderboard"])
app.include_router(suspicious.router, prefix=PREFIX, tags=["Suspicious Players"])
app.include_router(matchmaking.router, prefix=PREFIX, tags=["Matchmaking"])
app.include_router(simulator.router, prefix=PREFIX, tags=["Simulator"])


# ── Global exception handler ──────────────────────────────────────────────────
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error("unhandled_exception", path=str(request.url), error=str(exc))
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred."},
    )


@app.get("/", tags=["Root"])
async def root():
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "health": "/health",
    }
