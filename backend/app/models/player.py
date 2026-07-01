"""Player ORM model."""
from datetime import datetime
from sqlalchemy import String, DateTime, Float, Integer, Boolean, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base


class Player(Base):
    __tablename__ = "players"

    player_id: Mapped[str] = mapped_column(String(64), primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String(128), nullable=False)
    region: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    device: Mapped[str] = mapped_column(String(32), nullable=False)
    mmr: Mapped[float] = mapped_column(Float, default=1000.0, nullable=False)
    total_matches: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_kills: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_deaths: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    matches: Mapped[list["Match"]] = relationship("Match", back_populates="player")
    suspicious_flags: Mapped[list["SuspiciousPlayer"]] = relationship(
        "SuspiciousPlayer", back_populates="player"
    )
    leaderboard_entry: Mapped["Leaderboard"] = relationship(
        "Leaderboard", back_populates="player", uselist=False
    )

    def __repr__(self) -> str:
        return f"<Player {self.player_id} ({self.username})>"
