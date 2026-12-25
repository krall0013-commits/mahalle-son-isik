"""Run and checkpoint API payloads."""

from typing import Annotated
from uuid import UUID

from pydantic import Field, StrictInt, StrictStr, field_validator

from app.db.models import ReceivedVia
from app.domain.verifier import RunStatus, VerificationStatus
from app.schemas.common import StrictSchema

PositiveMs = Annotated[StrictInt, Field(gt=0)]
PositiveSequence = Annotated[StrictInt, Field(ge=1)]


class RunStartRequest(StrictSchema):
    ttl_ms: PositiveMs


class RunResponse(StrictSchema):
    run_id: UUID
    status: RunStatus
    verification_status: VerificationStatus | None
    created_at_utc_ms: StrictInt
    expires_at_utc_ms: StrictInt


class CheckpointInput(StrictSchema):
    seq: PositiveSequence
    event_id: Annotated[StrictStr, Field(min_length=1, max_length=128)]
    received_via: ReceivedVia
    payload: dict[str, object]

    @field_validator("received_via", mode="before")
    @classmethod
    def parse_received_via(cls, value: object) -> ReceivedVia:
        if isinstance(value, ReceivedVia):
            return value
        if type(value) is str:
            try:
                return ReceivedVia(value)
            except ValueError as error:
                raise ValueError("received_via must be SYNC or BUFFERED") from error
        raise ValueError("received_via must be SYNC or BUFFERED")


class CheckpointBatchRequest(StrictSchema):
    checkpoints: Annotated[list[CheckpointInput], Field(min_length=1, max_length=600)]


class CheckpointBatchResponse(StrictSchema):
    run_id: UUID
    persisted_count: StrictInt
    accepted: bool


class FinishRequest(StrictSchema):
    finish_request_id: Annotated[StrictStr, Field(min_length=1, max_length=128)]
    terminal_status: RunStatus
    payload: dict[str, object]

    @field_validator("terminal_status", mode="before")
    @classmethod
    def parse_terminal_status(cls, value: object) -> RunStatus:
        if isinstance(value, RunStatus):
            return value
        if type(value) is str:
            try:
                return RunStatus(value)
            except ValueError as error:
                raise ValueError("terminal_status is invalid") from error
        raise ValueError("terminal_status is invalid")

    @field_validator("terminal_status")
    @classmethod
    def terminal_only(cls, value: RunStatus) -> RunStatus:
        if value is RunStatus.ACTIVE:
            raise ValueError("terminal_status must be EXTRACTED or COLLAPSED")
        if value is RunStatus.EXPIRED:
            raise ValueError("EXPIRED is reserved for the TTL worker")
        return value


class FinishResponse(StrictSchema):
    run_id: UUID
    status: RunStatus
    verification_status: VerificationStatus
    finished_at_utc_ms: StrictInt
    payload: dict[str, object]


class RecoveryRequest(StrictSchema):
    recovery_request_id: Annotated[StrictStr, Field(min_length=1, max_length=128)]


class RecoveryResponse(StrictSchema):
    lost_bag_id: UUID
    recovered_at_utc_ms: StrictInt
    recovered_item_count: StrictInt
    bag_slots: StrictInt
