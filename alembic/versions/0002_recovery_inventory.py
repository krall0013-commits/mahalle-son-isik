"""Persist recovered inventory and recovery idempotency records."""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "0002_recovery_inventory"
down_revision = "0001_initial_v0_2_3"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "player_states",
        sa.Column(
            "items",
            sa.JSON().with_variant(postgresql.JSONB(), "postgresql"),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
    )
    op.create_table(
        "recovery_requests",
        sa.Column("recovery_request_id", sa.String(128), primary_key=True),
        sa.Column("lost_bag_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("canonical_request_hash", sa.String(64), nullable=False),
        sa.Column(
            "response",
            sa.JSON().with_variant(postgresql.JSONB(), "postgresql"),
            nullable=False,
        ),
        sa.Column("created_at_utc_ms", sa.BigInteger(), nullable=False),
        sa.ForeignKeyConstraint(["lost_bag_id"], ["lost_bags.id"], ondelete="CASCADE"),
    )


def downgrade() -> None:
    op.drop_table("recovery_requests")
    op.drop_column("player_states", "items")
