"""SuspiciousPlayer ORM model."""
from datetime import datetime
from sqlalchemy import String, DateTime, Float, Integer, ForeignKey, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base


class SuspiciousPlayer(Base):
    __tablename__ = "suspicious_players"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    player_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("players.player_id"), nullable=False, index=True
    )
    match_id: Mapped[str] = mapped_column(String(64), nullable=True)
    risk_level: Mapped[str] = mapped_column(String(16), nullable=False)  # low/medium/high
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    rule_triggered: Mapped[str] = mapped_column(String(128), nullable=False)
    score_per_minute: Mapped[float] = mapped_column(Float, nullable=True)
    kills: Mapped[int] = mapped_column(Integer, nullable=True)
    deaths: Mapped[int] = mapped_column(Integer, nullable=True)
    match_duration_seconds: Mapped[int] = mapped_column(Integer, nullable=True)
    flag_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    flagged_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )

    player: Mapped["Player"] = relationship("Player", back_populates="suspicious_flags")

    def __repr__(self) -> str:
        return f"<SuspiciousPlayer {self.player_id} risk={self.risk_level}>"
