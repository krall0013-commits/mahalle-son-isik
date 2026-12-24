import asyncio
import uuid

import pytest
from sqlalchemy import select

from app.db.models import LostBag, PlayerState, Run
from app.domain.verifier import RunStatus, VerificationStatus
from app.repositories.finish import (
    IdempotencyConflictError,
    finish_run_atomically,
)
from app.repositories.recovery import (
    RecoveryUnavailableError,
    recover_lost_bag_atomically,
)


@pytest.mark.integration
async def test_finish_idempotency_and_conflict(db):
    run_id = uuid.uuid4()
    async with db() as session:
        session.add(
            Run(
                id=run_id,
                owner_id="player",
                status=RunStatus.ACTIVE,
                verification_status=None,
                created_at_utc_ms=1,
                expires_at_utc_ms=10_000,
            )
        )
        await session.commit()

    async with db() as session:
        first = await finish_run_atomically(
            session,
            run_id,
            "finish-1",
            "hash-a",
            VerificationStatus.VERIFIED,
            RunStatus.EXTRACTED,
            {"result": "ok"},
            lambda: 2,
        )
    async with db() as session:
        repeated = await finish_run_atomically(
            session,
            run_id,
            "finish-1",
            "hash-a",
            VerificationStatus.REJECTED,
            RunStatus.COLLAPSED,
            {"result": "different"},
            lambda: 3,
        )
    assert repeated == first

    async with db() as session:
        with pytest.raises(IdempotencyConflictError):
            await finish_run_atomically(
                session,
                run_id,
                "finish-1",
                "hash-b",
                VerificationStatus.VERIFIED,
                RunStatus.EXTRACTED,
                {},
                lambda: 4,
            )


@pytest.mark.integration
async def test_first_terminal_finish_wins(db):
    run_id = uuid.uuid4()
    async with db() as session:
        session.add(
            Run(
                id=run_id,
                owner_id="player",
                status=RunStatus.ACTIVE,
                verification_status=None,
                created_at_utc_ms=1,
                expires_at_utc_ms=10_000,
            )
        )
        await session.commit()

    async def finish(request_id, status):
        async with db() as session:
            return await finish_run_atomically(
                session,
                run_id,
                request_id,
                f"hash-{request_id}",
                VerificationStatus.VERIFIED,
                status,
                {},
                lambda: 2,
            )

    extracted, collapsed = await asyncio.gather(
        finish("finish-extracted", RunStatus.EXTRACTED),
        finish("finish-collapsed", RunStatus.COLLAPSED),
    )
    assert extracted["status"] == collapsed["status"]
    assert extracted["status"] in {"EXTRACTED", "COLLAPSED"}


@pytest.mark.integration
async def test_recovery_lock_order_keeps_player_and_bag_unchanged(db):
    bag_id = uuid.uuid4()
    async with db() as session:
        session.add(
            PlayerState(
                player_id="player",
                bag_slots=8,
                state={"marker": "unchanged"},
                updated_at_utc_ms=1,
            )
        )
        session.add(
            LostBag(
                id=bag_id,
                player_id="player",
                base_slots=5,
                items=[{"item_id": "lamp"}],
                created_at_utc_ms=1,
            )
        )
        await session.commit()

    async with db() as session:
        with pytest.raises(RecoveryUnavailableError):
            await recover_lost_bag_atomically(session, bag_id, "player", lambda: 2)

    async with db() as session:
        player = await session.scalar(
            select(PlayerState).where(PlayerState.player_id == "player")
        )
        bag = await session.scalar(select(LostBag).where(LostBag.id == bag_id))
        assert player is not None
        assert bag is not None
        assert player.bag_slots == 8
        assert player.updated_at_utc_ms == 1
        assert bag.recovered_at_utc_ms is None
