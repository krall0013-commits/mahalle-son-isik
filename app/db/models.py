"""PostgreSQL persistence models."""

import enum
import uuid

from sqlalchemy import (
    JSON,
    BigInteger,
    CheckConstraint,
    Enum,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from app.domain.verifier import RunStatus, VerificationStatus

JsonDocument = JSON().with_variant(JSONB, "postgresql")


class Base(DeclarativeBase):
    pass


class ReceivedVia(str, enum.Enum):
    SYNC = "SYNC"
    BUFFERED = "BUFFERED"


class Run(Base):
    __tablename__ = "runs"
    __table_args__ = (
        CheckConstraint(
            "(status = 'ACTIVE' AND verification_status IS NULL) OR "
            "(status <> 'ACTIVE' AND verification_status IS NOT NULL)",
            name="ck_runs_active_verification_null",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    owner_id: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    status: Mapped[RunStatus] = mapped_column(
        Enum(RunStatus, name="run_status", native_enum=False, length=16),
        nullable=False,
        default=RunStatus.ACTIVE,
    )
    verification_status: Mapped[VerificationStatus | None] = mapped_column(
        Enum(
            VerificationStatus,
            name="verification_status",
            native_enum=False,
            length=16,
        ),
        nullable=True,
    )
    created_at_utc_ms: Mapped[int] = mapped_column(BigInteger, nullable=False)
    expires_at_utc_ms: Mapped[int] = mapped_column(
        BigInteger, nullable=False, index=True
    )
    finished_at_utc_ms: Mapped[int | None] = mapped_column(BigInteger)
    checkpoints: Mapped[list["Checkpoint"]] = relationship(
        back_populates="run", cascade="all, delete-orphan"
    )


class Checkpoint(Base):
    __tablename__ = "checkpoints"
    __table_args__ = (
        UniqueConstraint("run_id", "event_id", name="uq_checkpoints_run_event"),
        CheckConstraint("seq >= 1", name="ck_checkpoints_seq_positive"),
    )

    run_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("runs.id", ondelete="CASCADE"), primary_key=True
    )
    seq: Mapped[int] = mapped_column(Integer, primary_key=True)
    event_id: Mapped[str] = mapped_column(String(128), nullable=False)
    received_via: Mapped[ReceivedVia] = mapped_column(
        Enum(ReceivedVia, name="received_via", native_enum=False, length=8),
        nullable=False,
    )
    received_at_utc_ms: Mapped[int] = mapped_column(BigInteger, nullable=False)
    payload: Mapped[dict[str, object]] = mapped_column(JsonDocument, nullable=False)
    run: Mapped[Run] = relationship(back_populates="checkpoints")


class FinishRequest(Base):
    __tablename__ = "finish_requests"

    finish_request_id: Mapped[str] = mapped_column(String(128), primary_key=True)
    run_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("runs.id", ondelete="CASCADE"), nullable=False
    )
    canonical_request_hash: Mapped[str] = mapped_column(String(128), nullable=False)
    response: Mapped[dict[str, object]] = mapped_column(JsonDocument, nullable=False)
    created_at_utc_ms: Mapped[int] = mapped_column(BigInteger, nullable=False)


class RecoveryRequest(Base):
    __tablename__ = "recovery_requests"

    recovery_request_id: Mapped[str] = mapped_column(String(128), primary_key=True)
    lost_bag_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("lost_bags.id", ondelete="CASCADE"),
        nullable=False,
    )
    canonical_request_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    response: Mapped[dict[str, object]] = mapped_column(JsonDocument, nullable=False)
    created_at_utc_ms: Mapped[int] = mapped_column(BigInteger, nullable=False)


class PlayerState(Base):
    __tablename__ = "player_states"
    __table_args__ = (
        CheckConstraint(
            "bag_slots >= 0 AND bag_slots <= 8", name="ck_player_bag_slots"
        ),
    )

    player_id: Mapped[str] = mapped_column(String(128), primary_key=True)
    bag_slots: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    state: Mapped[dict[str, object]] = mapped_column(
        JsonDocument, nullable=False, default=dict
    )
    items: Mapped[list[dict[str, object]]] = mapped_column(
        JsonDocument, nullable=False, default=list
    )
    updated_at_utc_ms: Mapped[int] = mapped_column(BigInteger, nullable=False)


class LostBag(Base):
    __tablename__ = "lost_bags"
    __table_args__ = (
        CheckConstraint("base_slots >= 0", name="ck_lost_bag_base_slots"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    player_id: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    base_slots: Mapped[int] = mapped_column(Integer, nullable=False)
    items: Mapped[list[dict[str, object]]] = mapped_column(JsonDocument, nullable=False)
    created_at_utc_ms: Mapped[int] = mapped_column(BigInteger, nullable=False)
    recovered_at_utc_ms: Mapped[int | None] = mapped_column(BigInteger)
