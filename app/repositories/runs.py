"""PostgreSQL operations for runs and opaque checkpoint events."""

import uuid
from collections.abc import Callable, Sequence

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Checkpoint, Run
from app.domain.clock import system_clock_ms
from app.domain.rules import MAX_CHECKPOINTS, validate_json_document
from app.domain.verifier import RunStatus
from app.schemas.runs import CheckpointInput

Clock = Callable[[], int]


class RunNotFoundError(LookupError):
    pass


class RunNotActiveError(ValueError):
    pass


class CheckpointBudgetError(ValueError):
    pass


class DuplicateCheckpointError(ValueError):
    pass


async def create_run(
    session: AsyncSession,
    owner_id: str,
    ttl_ms: int,
    clock: Clock = system_clock_ms,
) -> Run:
    now = clock()
    run = Run(
        id=uuid.uuid4(),
        owner_id=owner_id,
        status=RunStatus.ACTIVE,
        verification_status=None,
        created_at_utc_ms=now,
        expires_at_utc_ms=now + ttl_ms,
    )
    session.add(run)
    await session.flush()
    return run


async def append_checkpoint_batch(
    session: AsyncSession,
    run_id: uuid.UUID,
    owner_id: str,
    checkpoints: Sequence[CheckpointInput],
    clock: Clock = system_clock_ms,
) -> int:
    run = await session.scalar(
        select(Run)
        .where(Run.id == run_id, Run.owner_id == owner_id)
        .with_for_update()
    )
    if run is None:
        raise RunNotFoundError("run not found")
    if run.status is not RunStatus.ACTIVE:
        raise RunNotActiveError("terminal runs do not accept checkpoints")

    count = await session.scalar(
        select(func.count()).select_from(Checkpoint).where(Checkpoint.run_id == run_id)
    )
    if count is None or count + len(checkpoints) > MAX_CHECKPOINTS:
        raise CheckpointBudgetError("checkpoint budget exceeded")
    seqs = [checkpoint.seq for checkpoint in checkpoints]
    event_ids = [checkpoint.event_id for checkpoint in checkpoints]
    if len(set(seqs)) != len(seqs) or len(set(event_ids)) != len(event_ids):
        raise DuplicateCheckpointError("checkpoint batch contains duplicate keys")
    for checkpoint in checkpoints:
        validate_json_document(checkpoint.payload)
        session.add(
            Checkpoint(
                run_id=run_id,
                seq=checkpoint.seq,
                event_id=checkpoint.event_id,
                received_via=checkpoint.received_via,
                received_at_utc_ms=clock(),
                payload=checkpoint.payload,
            )
        )
    await session.flush()
    return len(checkpoints)
