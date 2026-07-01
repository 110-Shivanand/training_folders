"""Leaderboard ORM model."""
from datetime import datetime
from sqlalchemy import String, DateTime, Float, Integer, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base


class Leaderboard(Base):
    __tablename__ = "leaderboard"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    player_id: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("players.player_id"),
        nullable=False,
        unique=True,
        index=True,
    )
    region: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    composite_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    total_score: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    avg_kd_ratio: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    total_deaths: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    consistency_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    match_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    global_rank: Mapped[int] = mapped_column(Integer, nullable=True)
    regional_rank: Mapped[int] = mapped_column(Integer, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    player: Mapped["Player"] = relationship("Player", back_populates="leaderboard_entry")

    def __repr__(self) -> str:
        return f"<Leaderboard {self.player_id} rank={self.global_rank}>"
