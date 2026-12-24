"""Initial PostgreSQL persistence schema."""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "0001_initial_v0_2_3"
down_revision = None
branch_labels = None
depends_on = None

json_document = sa.JSON().with_variant(postgresql.JSONB(), "postgresql")


def upgrade() -> None:
    op.create_table(
        "runs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("owner_id", sa.String(128), nullable=False),
        sa.Column("status", sa.String(16), nullable=False),
        sa.Column("verification_status", sa.String(16), nullable=True),
        sa.Column("created_at_utc_ms", sa.BigInteger(), nullable=False),
        sa.Column("expires_at_utc_ms", sa.BigInteger(), nullable=False),
        sa.Column("finished_at_utc_ms", sa.BigInteger(), nullable=True),
        sa.CheckConstraint(
            "(status = 'ACTIVE' AND verification_status IS NULL) OR "
            "(status <> 'ACTIVE' AND verification_status IS NOT NULL)",
            name="ck_runs_active_verification_null",
        ),
    )
    op.create_index("ix_runs_owner_id", "runs", ["owner_id"])
    op.create_index("ix_runs_expires_at_utc_ms", "runs", ["expires_at_utc_ms"])
    op.create_table(
        "checkpoints",
        sa.Column("run_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("seq", sa.Integer(), nullable=False),
        sa.Column("event_id", sa.String(128), nullable=False),
        sa.Column("received_via", sa.String(8), nullable=False),
        sa.Column("received_at_utc_ms", sa.BigInteger(), nullable=False),
        sa.Column("payload", json_document, nullable=False),
        sa.ForeignKeyConstraint(["run_id"], ["runs.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("run_id", "seq"),
        sa.UniqueConstraint("run_id", "event_id", name="uq_checkpoints_run_event"),
        sa.CheckConstraint("seq >= 1", name="ck_checkpoints_seq_positive"),
    )
    op.create_table(
        "finish_requests",
        sa.Column("finish_request_id", sa.String(128), primary_key=True),
        sa.Column("run_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("canonical_request_hash", sa.String(128), nullable=False),
        sa.Column("response", json_document, nullable=False),
        sa.Column("created_at_utc_ms", sa.BigInteger(), nullable=False),
        sa.ForeignKeyConstraint(["run_id"], ["runs.id"], ondelete="CASCADE"),
    )
    op.create_table(
        "player_states",
        sa.Column("player_id", sa.String(128), primary_key=True),
        sa.Column("bag_slots", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("state", json_document, nullable=False),
        sa.Column("updated_at_utc_ms", sa.BigInteger(), nullable=False),
        sa.CheckConstraint(
            "bag_slots >= 0 AND bag_slots <= 8", name="ck_player_bag_slots"
        ),
    )
    op.create_table(
        "lost_bags",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("player_id", sa.String(128), nullable=False),
        sa.Column("base_slots", sa.Integer(), nullable=False),
        sa.Column("items", json_document, nullable=False),
        sa.Column("created_at_utc_ms", sa.BigInteger(), nullable=False),
        sa.Column("recovered_at_utc_ms", sa.BigInteger(), nullable=True),
        sa.CheckConstraint("base_slots >= 0", name="ck_lost_bag_base_slots"),
    )
    op.create_index("ix_lost_bags_player_id", "lost_bags", ["player_id"])


def downgrade() -> None:
    op.drop_index("ix_lost_bags_player_id", table_name="lost_bags")
    op.drop_table("lost_bags")
    op.drop_table("player_states")
    op.drop_table("finish_requests")
    op.drop_table("checkpoints")
    op.drop_index("ix_runs_expires_at_utc_ms", table_name="runs")
    op.drop_index("ix_runs_owner_id", table_name="runs")
    op.drop_table("runs")
