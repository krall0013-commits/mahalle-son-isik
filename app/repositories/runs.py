"""PostgreSQL operations for runs and opaque checkpoint events."""

import uuid
from collections.abc import Callable, Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Checkpoint, Run
from app.domain.clock import system_clock_ms
from app.domain.idempotency import canonical_json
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


class CheckpointSequenceError(ValueError):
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
        select(Run).where(Run.id == run_id, Run.owner_id == owner_id).with_for_update()
    )
    if run is None:
        raise RunNotFoundError("run not found")
    if run.status is not RunStatus.ACTIVE:
        raise RunNotActiveError("terminal runs do not accept checkpoints")

    seqs = [checkpoint.seq for checkpoint in checkpoints]
    event_ids = [checkpoint.event_id for checkpoint in checkpoints]
    if len(set(seqs)) != len(seqs) or len(set(event_ids)) != len(event_ids):
        raise DuplicateCheckpointError("checkpoint batch contains duplicate keys")
    if seqs != sorted(seqs):
        raise CheckpointSequenceError("checkpoint batch must be in sequence order")

    existing = (
        await session.scalars(
            select(Checkpoint)
            .where(Checkpoint.run_id == run_id)
            .order_by(Checkpoint.seq)
        )
    ).all()
    by_seq = {checkpoint.seq: checkpoint for checkpoint in existing}
    by_event_id = {checkpoint.event_id: checkpoint for checkpoint in existing}
    last_seq = max(by_seq, default=0)
    new_count = 0
    inserts: list[CheckpointInput] = []
    for checkpoint in checkpoints:
        validate_json_document(checkpoint.payload)
        persisted = by_seq.get(checkpoint.seq)
        if persisted is not None:
            is_same_event = persisted.event_id == checkpoint.event_id
            is_same_source = persisted.received_via is checkpoint.received_via
            is_same_payload = canonical_json(persisted.payload) == canonical_json(
                checkpoint.payload
            )
            if not (is_same_event and is_same_source and is_same_payload):
                raise DuplicateCheckpointError(
                    "checkpoint sequence conflicts with persisted event"
                )
            continue
        prior_event = by_event_id.get(checkpoint.event_id)
        if prior_event is not None:
            raise DuplicateCheckpointError(
                "checkpoint event_id already exists at another sequence"
            )
        if checkpoint.seq != last_seq + 1:
            raise CheckpointSequenceError(
                f"expected checkpoint seq {last_seq + 1}, got {checkpoint.seq}"
            )
        if checkpoint.seq > MAX_CHECKPOINTS:
            raise CheckpointBudgetError("checkpoint budget exceeded")
        last_seq = checkpoint.seq
        new_count += 1
        inserts.append(checkpoint)

    for checkpoint in inserts:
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
    return new_count
