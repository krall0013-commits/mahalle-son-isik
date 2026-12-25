import os
import subprocess
import sys

import psycopg
import pytest


@pytest.mark.integration
def test_alembic_upgrade_head(postgres_url):
    plain_url = postgres_url.replace("postgresql+psycopg://", "postgresql://")
    with psycopg.connect(plain_url, autocommit=True) as connection:
        connection.execute("DROP SCHEMA public CASCADE")
        connection.execute("CREATE SCHEMA public")
    env = os.environ.copy()
    env["DATABASE_URL"] = postgres_url
    result = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=".",
        check=False,
        env=env,
        text=True,
        capture_output=True,
        timeout=60,
    )
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.integration
def test_alembic_downgrade_base_and_reupgrade_head(postgres_url):
    """The complete migration chain can be rolled back and applied again."""
    plain_url = postgres_url.replace("postgresql+psycopg://", "postgresql://")
    with psycopg.connect(plain_url, autocommit=True) as connection:
        connection.execute("DROP SCHEMA public CASCADE")
        connection.execute("CREATE SCHEMA public")

    env = os.environ.copy()
    env["DATABASE_URL"] = postgres_url

    upgrade = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=".",
        check=False,
        env=env,
        text=True,
        capture_output=True,
        timeout=60,
    )
    assert upgrade.returncode == 0, upgrade.stdout + upgrade.stderr

    downgrade = subprocess.run(
        [sys.executable, "-m", "alembic", "downgrade", "base"],
        cwd=".",
        check=False,
        env=env,
        text=True,
        capture_output=True,
        timeout=60,
    )
    assert downgrade.returncode == 0, downgrade.stdout + downgrade.stderr

    with psycopg.connect(plain_url) as connection:
        remaining = connection.execute(
            """
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public'
              AND table_name <> 'alembic_version'
            """
        ).fetchall()
        assert remaining == []

    reupgrade = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=".",
        check=False,
        env=env,
        text=True,
        capture_output=True,
        timeout=60,
    )
    assert reupgrade.returncode == 0, reupgrade.stdout + reupgrade.stderr
