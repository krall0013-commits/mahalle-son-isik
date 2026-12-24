"""Model A finish-request persistence and atomic terminal transitions."""

import uuid
from collections.abc import Callable
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import FinishRequest, Run
from app.domain.clock import system_clock_ms
from app.domain.verifier import RunStatus, VerificationStatus

Clock = Callable[[], int]


class IdempotencyConflictError(ValueError):
    pass


async def finish_run_atomically(
    session: AsyncSession,
    run_id: uuid.UUID,
    finish_request_id: str,
    canonical_request_hash: str,
    verification_status: VerificationStatus,
    terminal_status: RunStatus,
    response: dict[str, Any],
    clock: Clock = system_clock_ms,
) -> dict[str, Any]:
    if terminal_status is RunStatus.ACTIVE:
        raise ValueError("finish terminal status must not be ACTIVE")
    now = clock()

    async with session.begin():
        existing_request = await session.scalar(
            select(FinishRequest).where(
                FinishRequest.finish_request_id == finish_request_id
            )
        )
        if existing_request is not None:
            if existing_request.canonical_request_hash != canonical_request_hash:
                raise IdempotencyConflictError("IDEMPOTENCY_KEY_CONFLICT")
            return existing_request.response

        run = await session.scalar(
            select(Run).where(Run.id == run_id).with_for_update()
        )
        if run is None:
            raise LookupError("run not found")

        if run.status is RunStatus.ACTIVE:
            run.status = terminal_status
            run.verification_status = verification_status
            run.finished_at_utc_ms = now

        persisted_response = {
            **response,
            "run_id": str(run_id),
            "status": run.status.value,
            "verification_status": (
                run.verification_status.value
                if run.verification_status is not None
                else None
            ),
            "finished_at_utc_ms": run.finished_at_utc_ms,
        }
        request = FinishRequest(
            finish_request_id=finish_request_id,
            run_id=run_id,
            canonical_request_hash=canonical_request_hash,
            response=persisted_response,
            created_at_utc_ms=now,
        )
        session.add(request)
        try:
            await session.flush()
        except IntegrityError as error:
            await session.rollback()
            raise IdempotencyConflictError("IDEMPOTENCY_KEY_CONFLICT") from error
        return persisted_response
