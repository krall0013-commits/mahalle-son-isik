"""Run and checkpoint API payloads."""

from typing import Annotated
from uuid import UUID

from pydantic import Field, StrictInt, StrictStr

from app.db.models import ReceivedVia
from app.domain.verifier import RunStatus, VerificationStatus
from app.schemas.common import StrictSchema

PositiveMs = Annotated[StrictInt, Field(gt=0)]
PositiveSequence = Annotated[StrictInt, Field(ge=1)]


class RunStartRequest(StrictSchema):
    owner_id: Annotated[StrictStr, Field(min_length=1, max_length=128)]
    ttl_ms: PositiveMs


class RunResponse(StrictSchema):
    run_id: UUID
    owner_id: str
    status: RunStatus
    verification_status: VerificationStatus | None
    created_at_utc_ms: StrictInt
    expires_at_utc_ms: StrictInt


class CheckpointInput(StrictSchema):
    seq: PositiveSequence
    event_id: Annotated[StrictStr, Field(min_length=1, max_length=128)]
    received_via: ReceivedVia
    payload: dict[str, object]


class CheckpointBatchRequest(StrictSchema):
    checkpoints: Annotated[list[CheckpointInput], Field(min_length=1, max_length=600)]


class CheckpointBatchResponse(StrictSchema):
    run_id: UUID
    persisted_count: StrictInt
    accepted: bool
