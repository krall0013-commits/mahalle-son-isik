"""ARQ worker and Redis configuration."""

import os

from arq.connections import RedisSettings

from app.worker.expire_runs import expire_runs_task


class WorkerSettings:
    functions = (expire_runs_task,)
    redis_settings = RedisSettings.from_dsn(
        os.getenv("REDIS_URL", "redis://localhost:6379/0")
    )
    cron_jobs = ()
    max_jobs = 10
    job_timeout = 30
