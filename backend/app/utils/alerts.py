"""Alerts module — Slack and email notifications removed.
Logging-based alerts only. Extend this file to add your own notification channel.
"""
from app.core.logging import get_logger

logger = get_logger(__name__)


def log_alert(message: str, level: str = "warning") -> None:
    """Emit a structured log entry at the requested level. Use this as a hook
    point to add a notification channel later (PagerDuty, OpsGenie, etc.)."""
    if level == "critical":
        logger.error("alert", message=message, level=level)
    elif level == "warning":
        logger.warning("alert", message=message, level=level)
    else:
        logger.info("alert", message=message, level=level)
