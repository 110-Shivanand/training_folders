"""Health, readiness, and metrics endpoints for Kubernetes probes."""
import time
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.db.base import get_db
from app.core.config import get_settings
from app.utils.metrics import get_metrics_summary

router = APIRouter()
settings = get_settings()

_start_time = time.time()


@router.get("/health", tags=["Observability"], summary="Liveness probe")
async def health():
    """Kubernetes liveness probe — returns 200 if the process is alive."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "uptime_seconds": round(time.time() - _start_time, 1),
    }


@router.get("/ready", tags=["Observability"], summary="Readiness probe")
async def readiness(db: AsyncSession = Depends(get_db)):
    """
    Kubernetes readiness probe.
    Returns 200 when PostgreSQL is reachable, 503 otherwise.
    """
    checks: dict[str, str] = {}
    try:
        await db.execute(text("SELECT 1"))
        checks["database"] = "ok"
    except Exception as exc:
        checks["database"] = f"error: {exc}"

    all_ok = all(v == "ok" for v in checks.values())
    return JSONResponse(
        status_code=200 if all_ok else 503,
        content={
            "status": "ready" if all_ok else "degraded",
            "checks": checks,
        },
    )


@router.get("/metrics", tags=["Observability"], summary="Application metrics")
async def metrics():
    """Expose application-level metrics: request counts, error rates, response times."""
    result = {
        "uptime_seconds": round(time.time() - _start_time, 2),
        "app_version": settings.APP_VERSION,
        "endpoints": get_metrics_summary(),
    }
    try:
        import psutil
        proc = psutil.Process()
        result["process"] = {
            "cpu_percent": proc.cpu_percent(interval=0.1),
            "memory_mb": round(proc.memory_info().rss / 1024 / 1024, 2),
            "threads": proc.num_threads(),
        }
    except ImportError:
        result["process"] = {"note": "install psutil for process metrics"}
    return result
