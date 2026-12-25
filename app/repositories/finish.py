"""Model A finish-request persistence and atomic terminal transitions."""

import uuid
from collections.abc import Callable
from typing import Any

from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import FinishRequest, Run
from app.domain.clock import system_clock_ms
from app.domain.idempotency import canonical_request_hash
from app.domain.verifier import RunStatus, VerificationStatus

Clock = Callable[[], int]


class IdempotencyConflictError(ValueError):
    pass


class RunAlreadyTerminalError(ValueError):
    pass


class RunNotFoundError(LookupError):
    pass


def finish_payload_hash(
    run_id: uuid.UUID, terminal_status: RunStatus, payload: dict[str, Any]
) -> str:
    return canonical_request_hash(
        {
            "run_id": str(run_id),
            "terminal_status": terminal_status.value,
            "payload": payload,
        }
    )


async def _load_finish_request(
    session: AsyncSession, request_id: str
) -> FinishRequest | None:
    return await session.scalar(
        select(FinishRequest).where(FinishRequest.finish_request_id == request_id)
    )


async def finish_run_atomically(
    session: AsyncSession,
    run_id: uuid.UUID,
    owner_id: str,
    finish_request_id: str,
    request_hash: str,
    terminal_status: RunStatus,
    payload: dict[str, Any],
    clock: Clock = system_clock_ms,
) -> dict[str, Any]:
    if terminal_status not in (RunStatus.EXTRACTED, RunStatus.COLLAPSED):
        raise ValueError("finish terminal status must be EXTRACTED or COLLAPSED")
    now = clock()

    try:
        async with session.begin():
            # Serialize request IDs even when callers race against different runs.
            await session.execute(
                text("SELECT pg_advisory_xact_lock(hashtextextended(:request_id, 0))"),
                {"request_id": finish_request_id},
            )
            previous = await _load_finish_request(session, finish_request_id)
            if previous is not None:
                if previous.canonical_request_hash != request_hash:
                    raise IdempotencyConflictError("IDEMPOTENCY_KEY_CONFLICT")
                if previous.run_id != run_id:
                    raise IdempotencyConflictError("IDEMPOTENCY_KEY_CONFLICT")
                return previous.response

            run = await session.scalar(
                select(Run)
                .where(Run.id == run_id, Run.owner_id == owner_id)
                .with_for_update()
            )
            if run is None:
                raise RunNotFoundError("run not found")
            if run.status is not RunStatus.ACTIVE:
                raise RunAlreadyTerminalError("RUN_ALREADY_TERMINAL")

            run.status = terminal_status
            run.verification_status = VerificationStatus.UNVERIFIED
            run.finished_at_utc_ms = now
            response = {
                "run_id": str(run_id),
                "status": run.status.value,
                "verification_status": run.verification_status.value,
                "finished_at_utc_ms": now,
                "payload": payload,
            }
            session.add(
                FinishRequest(
                    finish_request_id=finish_request_id,
                    run_id=run_id,
                    canonical_request_hash=request_hash,
                    response=response,
                    created_at_utc_ms=now,
                )
            )
            await session.flush()
            return response
    except IntegrityError as error:
        # The transaction context has rolled back before retrying the lookup.
        if getattr(getattr(error.orig, "diag", None), "constraint_name", None) not in (
            "finish_requests_pkey",
            "pk_finish_requests",
        ):
            raise
        async with session.begin():
            previous = await _load_finish_request(session, finish_request_id)
            if previous is not None and previous.run_id == run_id:
                if previous.canonical_request_hash == request_hash:
                    return previous.response
                raise IdempotencyConflictError("IDEMPOTENCY_KEY_CONFLICT") from error
        raise IdempotencyConflictError("IDEMPOTENCY_KEY_CONFLICT") from error
