"""Align recovery idempotency and add persistent Echo records."""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "0003_recovery_key_and_echoes"
down_revision = "0002_recovery_inventory"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_constraint(
        "recovery_requests_pkey", "recovery_requests", type_="primary"
    )
    op.alter_column(
        "recovery_requests",
        "lost_bag_id",
        new_column_name="bag_id",
        existing_type=postgresql.UUID(as_uuid=True),
    )
    op.create_primary_key(
        "recovery_requests_pkey",
        "recovery_requests",
        ["recovery_request_id", "bag_id"],
    )

    op.create_table(
        "echoes",
        sa.Column("echo_id", sa.String(128), primary_key=True),
        sa.Column("tile_id", sa.String(128), nullable=False),
        sa.Column("kind", sa.String(64), nullable=False),
        sa.Column("owner_id_hash", sa.String(128), nullable=False),
        sa.Column("owner_tier", sa.String(32), nullable=True),
        sa.Column("drain_reduction", sa.Float(), nullable=False),
        sa.Column("base_priority", sa.Float(), nullable=False),
        sa.Column("created_at_utc_ms", sa.BigInteger(), nullable=False),
        sa.Column("expires_at_utc_ms", sa.BigInteger(), nullable=False),
        sa.Column("revoked_at_utc_ms", sa.BigInteger(), nullable=True),
        sa.CheckConstraint(
            "drain_reduction >= 0 AND drain_reduction <= 0.25",
            name="ck_echoes_drain_reduction_range",
        ),
        sa.CheckConstraint(
            "base_priority >= 0 AND base_priority <= 1",
            name="ck_echoes_base_priority_range",
        ),
        sa.CheckConstraint(
            "expires_at_utc_ms > created_at_utc_ms",
            name="ck_echoes_expiry_after_creation",
        ),
    )
    op.create_index("ix_echoes_tile_id", "echoes", ["tile_id"])
    op.create_index(
        "ix_echoes_tile_expires",
        "echoes",
        ["tile_id", "expires_at_utc_ms"],
        postgresql_where=sa.text("revoked_at_utc_ms IS NULL"),
    )


def downgrade() -> None:
    op.drop_index("ix_echoes_tile_expires", table_name="echoes")
    op.drop_index("ix_echoes_tile_id", table_name="echoes")
    op.drop_table("echoes")
    op.drop_constraint(
        "recovery_requests_pkey", "recovery_requests", type_="primary"
    )
    op.alter_column(
        "recovery_requests",
        "bag_id",
        new_column_name="lost_bag_id",
        existing_type=sa.dialects.postgresql.UUID(as_uuid=True),
    )
    op.create_primary_key(
        "recovery_requests_pkey",
        "recovery_requests",
        ["recovery_request_id"],
    )
