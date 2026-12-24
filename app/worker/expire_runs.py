"""Atomically expire due runs using PostgreSQL row-level locks."""

from collections.abc import Callable

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Run
from app.domain.clock import system_clock_ms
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
            run.status = RunStatus.EXPIRED
            run.verification_status = VerificationStatus.UNVERIFIED
            run.finished_at_utc_ms = now
        return len(runs)


async def expire_runs_task(ctx: dict[str, object]) -> int:
    session_factory = ctx["session_factory"]
    if not callable(session_factory):
        raise TypeError("session_factory must be callable")
    async with session_factory() as session:  # type: ignore[operator]
        return await expire_due_runs(session)
