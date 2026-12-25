import uuid

import httpx
import pytest
from sqlalchemy import select

from app.auth import authenticated_player_id
from app.db.models import Checkpoint
from app.db.session import get_session
from app.main import app


@pytest.mark.integration
async def test_buffered_checkpoint_commit_finish_idempotency_and_terminal_rejection(db):
    async def authenticated_player():
        return "player"

    async def override_session():
        async with db() as session:
            yield session

    app.dependency_overrides[authenticated_player_id] = authenticated_player
    app.dependency_overrides[get_session] = override_session
    transport = httpx.ASGITransport(app=app)
    try:
        async with httpx.AsyncClient(
            transport=transport, base_url="http://test"
        ) as client:
            started = await client.post("/runs", json={"ttl_ms": 100_000})
            assert started.status_code == 201
            run_id = uuid.UUID(started.json()["run_id"])

            checkpoint_payload = {
                "checkpoints": [
                    {
                        "seq": 1,
                        "event_id": "buffered-1",
                        "received_via": "BUFFERED",
                        "payload": {"event": "opaque"},
                    }
                ]
            }
            checkpoint_response = await client.post(
                f"/runs/{run_id}/checkpoints",
                json=checkpoint_payload,
            )
            # The API derives ownership from the signed-auth dependency, not query data.
            assert checkpoint_response.status_code == 200
            assert checkpoint_response.json()["accepted"] is True
            async with db() as session:
                stored = await session.scalar(
                    select(Checkpoint).where(
                        Checkpoint.run_id == run_id,
                        Checkpoint.seq == 1,
                    )
                )
                assert stored is not None

            finish_body = {
                "finish_request_id": "finish-api-1",
                "terminal_status": "EXTRACTED",
                "payload": {"client_result": "opaque"},
            }
            first = await client.post(f"/runs/{run_id}/finish", json=finish_body)
            replay = await client.post(f"/runs/{run_id}/finish", json=finish_body)
            assert first.status_code == replay.status_code == 200
            assert first.json() == replay.json()
            assert first.json()["verification_status"] == "UNVERIFIED"

            conflict = await client.post(
                f"/runs/{run_id}/finish",
                json={**finish_body, "payload": {"different": True}},
            )
            assert conflict.status_code == 409
            assert conflict.json()["detail"]["code"] == "IDEMPOTENCY_KEY_CONFLICT"

            terminal = await client.post(
                f"/runs/{run_id}/finish",
                json={**finish_body, "finish_request_id": "finish-api-2"},
            )
            assert terminal.status_code == 409
            assert terminal.json()["detail"]["code"] == "RUN_ALREADY_TERMINAL"

            late_checkpoint = await client.post(
                f"/runs/{run_id}/checkpoints",
                json={
                    "checkpoints": [
                        {
                            "seq": 2,
                            "event_id": "late",
                            "received_via": "SYNC",
                            "payload": {},
                        }
                    ]
                },
            )
            assert late_checkpoint.status_code == 409
    finally:
        app.dependency_overrides.clear()
