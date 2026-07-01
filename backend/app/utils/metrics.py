"""Middleware and utilities for tracking API response times and error rates."""
import time
from collections import defaultdict
from typing import Callable
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from app.core.logging import get_logger

logger = get_logger(__name__)

# In-memory metrics store (use Prometheus/Loki in production)
_metrics: dict = {
    "request_count": defaultdict(int),
    "error_count": defaultdict(int),
    "response_times": defaultdict(list),
}


class MetricsMiddleware(BaseHTTPMiddleware):
    """Track request counts, error rates, and response times per endpoint."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start = time.perf_counter()
        path = request.url.path
        method = request.method

        try:
            response = await call_next(request)
            duration_ms = (time.perf_counter() - start) * 1000

            key = f"{method}:{path}"
            _metrics["request_count"][key] += 1
            _metrics["response_times"][key].append(round(duration_ms, 2))
            # Keep only last 1000 samples per endpoint
            if len(_metrics["response_times"][key]) > 1000:
                _metrics["response_times"][key] = _metrics["response_times"][key][-1000:]

            if response.status_code >= 400:
                _metrics["error_count"][key] += 1

            logger.info(
                "http_request",
                method=method,
                path=path,
                status_code=response.status_code,
                duration_ms=round(duration_ms, 2),
            )
            return response

        except Exception as exc:
            key = f"{method}:{path}"
            _metrics["error_count"][key] += 1
            logger.error("http_request_error", method=method, path=path, error=str(exc))
            raise


def get_metrics_summary() -> dict:
    """Return a summary of current metrics."""
    summary = {}
    for key, count in _metrics["request_count"].items():
        times = _metrics["response_times"].get(key, [])
        avg_ms = sum(times) / len(times) if times else 0
        summary[key] = {
            "request_count": count,
            "error_count": _metrics["error_count"].get(key, 0),
            "avg_response_ms": round(avg_ms, 2),
            "p95_response_ms": round(sorted(times)[int(len(times) * 0.95)] if len(times) > 1 else avg_ms, 2),
        }
    return summary
