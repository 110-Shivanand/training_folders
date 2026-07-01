"""Initial database schema.

Revision ID: 001
Revises: 
Create Date: 2024-01-01 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # players table
    op.create_table(
        "players",
        sa.Column("player_id", sa.String(64), primary_key=True),
        sa.Column("username", sa.String(128), nullable=False),
        sa.Column("region", sa.String(32), nullable=False),
        sa.Column("device", sa.String(32), nullable=False),
        sa.Column("mmr", sa.Float, nullable=False, server_default="1000.0"),
        sa.Column("total_matches", sa.Integer, nullable=False, server_default="0"),
        sa.Column("total_score", sa.Integer, nullable=False, server_default="0"),
        sa.Column("total_kills", sa.Integer, nullable=False, server_default="0"),
        sa.Column("total_deaths", sa.Integer, nullable=False, server_default="0"),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default="true"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_players_region", "players", ["region"])

    # matches table
    op.create_table(
        "matches",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("match_id", sa.String(64), nullable=False),
        sa.Column("player_id", sa.String(64), sa.ForeignKey("players.player_id"), nullable=False),
        sa.Column("region", sa.String(32), nullable=False),
        sa.Column("device", sa.String(32), nullable=False),
        sa.Column("ping", sa.Integer, nullable=False),
        sa.Column("score", sa.Integer, nullable=False),
        sa.Column("kills", sa.Integer, nullable=False),
        sa.Column("deaths", sa.Integer, nullable=False),
        sa.Column("match_duration_seconds", sa.Integer, nullable=False),
        sa.Column("kd_ratio", sa.Float, nullable=False, server_default="0.0"),
        sa.Column("score_per_minute", sa.Float, nullable=False, server_default="0.0"),
        sa.Column("played_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_matches_match_id", "matches", ["match_id"])
    op.create_index("ix_matches_player_id", "matches", ["player_id"])
    op.create_index("ix_matches_region", "matches", ["region"])
    op.create_index("ix_matches_played_at", "matches", ["played_at"])

    # leaderboard table
    op.create_table(
        "leaderboard",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("player_id", sa.String(64), sa.ForeignKey("players.player_id"), nullable=False, unique=True),
        sa.Column("region", sa.String(32), nullable=False),
        sa.Column("composite_score", sa.Float, nullable=False, server_default="0.0"),
        sa.Column("total_score", sa.Integer, nullable=False, server_default="0"),
        sa.Column("avg_kd_ratio", sa.Float, nullable=False, server_default="0.0"),
        sa.Column("total_deaths", sa.Integer, nullable=False, server_default="0"),
        sa.Column("consistency_score", sa.Float, nullable=False, server_default="0.0"),
        sa.Column("match_count", sa.Integer, nullable=False, server_default="0"),
        sa.Column("global_rank", sa.Integer, nullable=True),
        sa.Column("regional_rank", sa.Integer, nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_leaderboard_player_id", "leaderboard", ["player_id"])
    op.create_index("ix_leaderboard_region", "leaderboard", ["region"])

    # suspicious_players table
    op.create_table(
        "suspicious_players",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("player_id", sa.String(64), sa.ForeignKey("players.player_id"), nullable=False),
        sa.Column("match_id", sa.String(64), nullable=True),
        sa.Column("risk_level", sa.String(16), nullable=False),
        sa.Column("reason", sa.Text, nullable=False),
        sa.Column("rule_triggered", sa.String(128), nullable=False),
        sa.Column("score_per_minute", sa.Float, nullable=True),
        sa.Column("kills", sa.Integer, nullable=True),
        sa.Column("deaths", sa.Integer, nullable=True),
        sa.Column("match_duration_seconds", sa.Integer, nullable=True),
        sa.Column("flag_count", sa.Integer, nullable=False, server_default="1"),
        sa.Column("flagged_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_suspicious_player_id", "suspicious_players", ["player_id"])
    op.create_index("ix_suspicious_flagged_at", "suspicious_players", ["flagged_at"])


def downgrade() -> None:
    op.drop_table("suspicious_players")
    op.drop_table("leaderboard")
    op.drop_table("matches")
    op.drop_table("players")
