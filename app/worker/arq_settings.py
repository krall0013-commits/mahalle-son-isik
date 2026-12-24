"""ARQ worker and Redis configuration."""

import os

from arq import cron
from arq.connections import RedisSettings

from app.db.session import SessionFactory, engine
from app.worker.expire_runs import expire_runs_task


async def startup(ctx: dict[str, object]) -> None:
    ctx["session_factory"] = SessionFactory


async def shutdown(ctx: dict[str, object]) -> None:
    del ctx
    await engine.dispose()


class WorkerSettings:
    functions = (expire_runs_task,)
    redis_settings = RedisSettings.from_dsn(
        os.getenv("REDIS_URL", "redis://localhost:6379/0")
    )
    cron_jobs = (
        cron(
            expire_runs_task,
            name="expire_due_runs_every_30_seconds",
            second={0, 30},
            unique=True,
            timeout=25,
            max_tries=3,
        ),
    )
    on_startup = startup
    on_shutdown = shutdown
    max_jobs = 10
    job_timeout = 30
