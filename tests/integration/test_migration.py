import os
import subprocess

import pytest


@pytest.mark.integration
def test_alembic_upgrade_head(postgres_url):
    env = os.environ.copy()
    env["DATABASE_URL"] = postgres_url
    result = subprocess.run(
        ["alembic", "upgrade", "head"],
        cwd=".",
        check=False,
        env=env,
        text=True,
        capture_output=True,
        timeout=60,
    )
    assert result.returncode == 0, result.stdout + result.stderr
