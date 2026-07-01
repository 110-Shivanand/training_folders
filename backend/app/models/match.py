"""Match ORM model."""
from datetime import datetime
from sqlalchemy import String, DateTime, Float, Integer, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base


class Match(Base):
    __tablename__ = "matches"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    match_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    player_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("players.player_id"), nullable=False, index=True
    )
    region: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    device: Mapped[str] = mapped_column(String(32), nullable=False)
    ping: Mapped[int] = mapped_column(Integer, nullable=False)
    score: Mapped[int] = mapped_column(Integer, nullable=False)
    kills: Mapped[int] = mapped_column(Integer, nullable=False)
    deaths: Mapped[int] = mapped_column(Integer, nullable=False)
    match_duration_seconds: Mapped[int] = mapped_column(Integer, nullable=False)
    # Derived metrics stored for quick access
    kd_ratio: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    score_per_minute: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    played_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )

    player: Mapped["Player"] = relationship("Player", back_populates="matches")

    def __repr__(self) -> str:
        return f"<Match {self.match_id} | Player {self.player_id}>"
