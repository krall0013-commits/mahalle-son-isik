from arq.cron import CronJob

from app.worker.arq_settings import WorkerSettings


def test_ttl_worker_has_a_30_second_cron_and_retry_budget():
    assert len(WorkerSettings.cron_jobs) == 1
    job = WorkerSettings.cron_jobs[0]
    assert isinstance(job, CronJob)
    assert job.second == {0, 30}
    assert job.max_tries == 3
    assert job.timeout_s == 25
