"""Atomically expire due runs using PostgreSQL row-level locks."""

from collections.abc import Callable

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import FinishRequest, Run
from app.domain.clock import system_clock_ms
from app.domain.idempotency import canonical_request_hash
from app.domain.verifier import RunStatus, VerificationStatus

Clock = Callable[[], int]


async def expire_due_runs(session: AsyncSession, clock: Clock = system_clock_ms) -> int:
    now = clock()
    async with session.begin():
        runs = (
            await session.scalars(
                select(Run)
                .where(
                    Run.status == RunStatus.ACTIVE,
                    Run.expires_at_utc_ms <= now,
                )
                .order_by(Run.expires_at_utc_ms)
                .limit(100)
                .with_for_update(skip_locked=True)
            )
        ).all()
        for run in runs:
            response = {
                "run_id": str(run.id),
                "status": RunStatus.EXPIRED.value,
                "verification_status": VerificationStatus.UNVERIFIED.value,
                "finished_at_utc_ms": now,
                "reason": "TTL_EXPIRED",
            }
            run.status = RunStatus.EXPIRED
            run.verification_status = VerificationStatus.UNVERIFIED
            run.finished_at_utc_ms = now
            session.add(
                FinishRequest(
                    finish_request_id=f"sys_expire_{run.id}",
                    run_id=run.id,
                    canonical_request_hash=canonical_request_hash(
                        {
                            "run_id": str(run.id),
                            "status": RunStatus.EXPIRED.value,
                            "reason": "TTL_EXPIRED",
                        }
                    ),
                    response=response,
                    created_at_utc_ms=now,
                )
            )
        await session.flush()
        return len(runs)


async def expire_runs_task(ctx: dict[str, object]) -> int:
    session_factory = ctx["session_factory"]
    if not callable(session_factory):
        raise TypeError("session_factory must be callable")
    async with session_factory() as session:
        return await expire_due_runs(session)
