import asyncio
import uuid

import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import DBAPIError

from app.db.models import (
    Checkpoint,
    FinishRequest,
    LostBag,
    PlayerState,
    ReceivedVia,
    RecoveryRequest,
    Run,
)
from app.domain.verifier import RunStatus
from app.repositories.finish import (
    IdempotencyConflictError,
    RunAlreadyTerminalError,
    RunNotFoundError,
    finish_payload_hash,
    finish_run_atomically,
)
from app.repositories.recovery import (
    AlreadyRecoveredError,
    DecisionRequiredError,
    recover_lost_bag_atomically,
)
from app.repositories.runs import (
    CheckpointSequenceError,
    DuplicateCheckpointError,
    append_checkpoint_batch,
)
from app.schemas.runs import CheckpointInput
from app.worker.expire_runs import expire_due_runs


async def add_run(db, *, owner_id="player", expires_at_utc_ms=10_000):
    run_id = uuid.uuid4()
    async with db() as session:
        session.add(
            Run(
                id=run_id,
                owner_id=owner_id,
                status=RunStatus.ACTIVE,
                verification_status=None,
                created_at_utc_ms=1,
                expires_at_utc_ms=expires_at_utc_ms,
            )
        )
        await session.commit()
    return run_id


async def finish(db, run_id, request_id, status=RunStatus.EXTRACTED, owner_id="player"):
    payload = {"result": "ok"}
    async with db() as session:
        return await finish_run_atomically(
            session,
            run_id,
            owner_id,
            request_id,
            finish_payload_hash(run_id, status, payload),
            status,
            payload,
            lambda: 2,
        )


@pytest.mark.integration
async def test_finish_idempotency_terminal_conflict_and_request_conflict(db):
    run_id = await add_run(db)
    first = await finish(db, run_id, "finish-1")
    repeated = await finish(db, run_id, "finish-1")
    assert repeated == first

    async with db() as session:
        with pytest.raises(IdempotencyConflictError):
            await finish_run_atomically(
                session,
                run_id,
                "player",
                "finish-1",
                "different-hash",
                RunStatus.EXTRACTED,
                {"result": "different"},
                lambda: 3,
            )
    async with db() as session:
        with pytest.raises(RunAlreadyTerminalError):
            await finish(db, run_id, "finish-2")


@pytest.mark.integration
async def test_concurrent_same_finish_request_returns_same_committed_result(db):
    run_id = await add_run(db)
    first, replay = await asyncio.gather(
        finish(db, run_id, "finish-concurrent"),
        finish(db, run_id, "finish-concurrent"),
    )
    assert first == replay
    async with db() as session:
        requests = (
            await session.scalars(
                select(FinishRequest).where(
                    FinishRequest.finish_request_id == "finish-concurrent"
                )
            )
        ).all()
        assert len(requests) == 1


@pytest.mark.integration
async def test_finish_rejects_non_owner(db):
    run_id = await add_run(db, owner_id="owner")
    async with db() as session:
        with pytest.raises(RunNotFoundError):
            await finish_run_atomically(
                session,
                run_id,
                "attacker",
                "finish-foreign",
                "hash",
                RunStatus.EXTRACTED,
                {},
                lambda: 2,
            )


@pytest.mark.integration
async def test_finish_and_ttl_race_has_one_atomic_terminal_winner(db):
    run_id = await add_run(db, expires_at_utc_ms=1)

    async def expire():
        async with db() as session:
            return await expire_due_runs(session, lambda: 2)

    results = await asyncio.gather(
        expire(),
        finish(db, run_id, "finish-race"),
        return_exceptions=True,
    )
    assert (
        sum(result == 1 for result in results if isinstance(result, int))
        + sum(isinstance(result, dict) for result in results)
        >= 1
    )
    async with db() as session:
        run = await session.get(Run, run_id)
        requests = (
            await session.scalars(
                select(FinishRequest).where(FinishRequest.run_id == run_id)
            )
        ).all()
        assert run is not None
        assert run.status in (RunStatus.EXPIRED, RunStatus.EXTRACTED)
        assert run.verification_status is not None
        assert len(requests) == 1
        if run.status is RunStatus.EXPIRED:
            assert requests[0].finish_request_id == f"sys_expire_{run_id}"
        else:
            assert requests[0].finish_request_id == "finish-race"


@pytest.mark.integration
async def test_multiple_workers_only_create_one_system_finish(db):
    run_id = await add_run(db, expires_at_utc_ms=1)

    async def expire():
        async with db() as session:
            return await expire_due_runs(session, lambda: 2)

    assert sum(await asyncio.gather(expire(), expire())) == 1
    async with db() as session:
        request = await session.get(FinishRequest, f"sys_expire_{run_id}")
        assert request is not None
        assert request.run_id == run_id


@pytest.mark.integration
async def test_ttl_failure_rolls_back_and_retry_expires_run(db):
    run_id = await add_run(db, expires_at_utc_ms=1)
    async with db() as session:
        await session.execute(
            text(
                """
                CREATE FUNCTION reject_system_expiration() RETURNS trigger
                LANGUAGE plpgsql AS $$
                BEGIN
                    IF NEW.finish_request_id LIKE 'sys_expire_%' THEN
                        RAISE EXCEPTION 'injected TTL finish insert failure';
                    END IF;
                    RETURN NEW;
                END
                $$
                """
            )
        )
        await session.execute(
            text(
                "CREATE TRIGGER reject_system_expiration BEFORE INSERT "
                "ON finish_requests FOR EACH ROW EXECUTE FUNCTION "
                "reject_system_expiration()"
            )
        )
        await session.commit()
    async with db() as session:
        with pytest.raises(DBAPIError, match="injected TTL finish insert failure"):
            await expire_due_runs(session, lambda: 2)
    async with db() as session:
        run = await session.get(Run, run_id)
        assert run is not None
        assert run.status is RunStatus.ACTIVE
        await session.execute(
            text("DROP TRIGGER reject_system_expiration ON finish_requests")
        )
        await session.execute(text("DROP FUNCTION reject_system_expiration()"))
        await session.commit()
    async with db() as session:
        assert await expire_due_runs(session, lambda: 3) == 1
    async with db() as session:
        assert await expire_due_runs(session, lambda: 4) == 0
        run = await session.get(Run, run_id)
        request = await session.get(FinishRequest, f"sys_expire_{run_id}")
        assert run is not None and run.status is RunStatus.EXPIRED
        assert request is not None
        assert request.created_at_utc_ms == 3


@pytest.mark.integration
async def test_finish_insert_failure_rolls_back_terminal_transition(db):
    run_id = await add_run(db)
    async with db() as session:
        await session.execute(
            text(
                """
                CREATE FUNCTION reject_client_finish() RETURNS trigger
                LANGUAGE plpgsql AS $$
                BEGIN
                    IF NEW.finish_request_id = 'finish-retry' THEN
                        RAISE EXCEPTION 'injected finish insert failure';
                    END IF;
                    RETURN NEW;
                END
                $$
                """
            )
        )
        await session.execute(
            text(
                "CREATE TRIGGER reject_client_finish BEFORE INSERT "
                "ON finish_requests FOR EACH ROW EXECUTE FUNCTION "
                "reject_client_finish()"
            )
        )
        await session.commit()
    with pytest.raises(DBAPIError, match="injected finish insert failure"):
        await finish(db, run_id, "finish-retry")
    async with db() as session:
        run = await session.get(Run, run_id)
        assert run is not None and run.status is RunStatus.ACTIVE
        await session.execute(
            text("DROP TRIGGER reject_client_finish ON finish_requests")
        )
        await session.execute(text("DROP FUNCTION reject_client_finish()"))
        await session.commit()
    response = await finish(db, run_id, "finish-retry")
    assert response["status"] == RunStatus.EXTRACTED.value
    async with db() as session:
        run = await session.get(Run, run_id)
        request = await session.get(FinishRequest, "finish-retry")
        assert run is not None and run.status is RunStatus.EXTRACTED
        assert request is not None


@pytest.mark.integration
async def test_recovery_success_idempotency_and_already_recovered(db):
    """Success path uses memory-only items: non-memory selection remains deferred."""
    bag_id = uuid.uuid4()
    lost_items = [
        {"item_id": "memory-lamp", "is_memory": True},
        {"item_id": "memory-photo", "is_memory": True},
    ]
    async with db() as session:
        session.add(
            PlayerState(
                player_id="player",
                bag_slots=6,
                items=[{"item_id": f"existing-{i}", "slot_cost": 1} for i in range(6)],
                state={},
                updated_at_utc_ms=1,
            )
        )
        session.add(
            LostBag(
                id=bag_id,
                player_id="player",
                base_slots=5,
                items=lost_items,
                created_at_utc_ms=1,
            )
        )
        await session.commit()

    async with db() as session:
        first = await recover_lost_bag_atomically(
            session, bag_id, "player", "recover-1", lambda: 2
        )
    async with db() as session:
        replay = await recover_lost_bag_atomically(
            session, bag_id, "player", "recover-1", lambda: 3
        )
    assert replay == first

    async with db() as session:
        player = await session.get(PlayerState, "player")
        bag = await session.get(LostBag, bag_id)
        assert player is not None and player.bag_slots == 6
        assert player.items[-2:] == lost_items
        assert bag is not None and bag.recovered_at_utc_ms == 2

    async with db() as session:
        with pytest.raises(AlreadyRecoveredError):
            await recover_lost_bag_atomically(
                session, bag_id, "player", "recover-2", lambda: 4
            )


@pytest.mark.integration
async def test_same_recovery_request_id_can_target_different_bags(db):
    first_bag_id = uuid.uuid4()
    second_bag_id = uuid.uuid4()
    async with db() as session:
        session.add(
            PlayerState(
                player_id="player",
                bag_slots=0,
                items=[],
                state={},
                updated_at_utc_ms=1,
            )
        )
        for bag_id, item_id in (
            (first_bag_id, "memory-first"),
            (second_bag_id, "memory-second"),
        ):
            session.add(
                LostBag(
                    id=bag_id,
                    player_id="player",
                    base_slots=0,
                    items=[{"item_id": item_id, "is_memory": True}],
                    created_at_utc_ms=1,
                )
            )
        await session.commit()

    async with db() as session:
        first = await recover_lost_bag_atomically(
            session, first_bag_id, "player", "recover-shared", lambda: 2
        )
    async with db() as session:
        second = await recover_lost_bag_atomically(
            session, second_bag_id, "player", "recover-shared", lambda: 3
        )

    assert first["lost_bag_id"] == str(first_bag_id)
    assert second["lost_bag_id"] == str(second_bag_id)
    async with db() as session:
        requests = (
            await session.scalars(
                select(RecoveryRequest).where(
                    RecoveryRequest.recovery_request_id == "recover-shared"
                )
            )
        ).all()
        assert len(requests) == 2
        assert {request.bag_id for request in requests} == {
            first_bag_id,
            second_bag_id,
        }


@pytest.mark.integration
async def test_insufficient_recovery_capacity_changes_nothing(db):
    """Under deferred item-selection, non-memory bags raise DecisionRequired
    before capacity mutation; state must remain unchanged.
    """
    bag_id = uuid.uuid4()
    async with db() as session:
        session.add(
            PlayerState(
                player_id="player",
                bag_slots=8,
                items=[{"item_id": f"existing-{i}", "slot_cost": 1} for i in range(8)],
                state={},
                updated_at_utc_ms=1,
            )
        )
        session.add(
            LostBag(
                id=bag_id,
                player_id="player",
                base_slots=5,
                items=[{"item_id": "lamp", "slot_cost": 1}],
                created_at_utc_ms=1,
            )
        )
        await session.commit()
    async with db() as session:
        with pytest.raises(DecisionRequiredError):
            await recover_lost_bag_atomically(
                session, bag_id, "player", "recover-too-full", lambda: 2
            )
    async with db() as session:
        player = await session.get(PlayerState, "player")
        bag = await session.get(LostBag, bag_id)
        assert player is not None and player.bag_slots == 8
        assert player.updated_at_utc_ms == 1
        assert len(player.items) == 8
        assert bag is not None and bag.recovered_at_utc_ms is None
        previous = await session.scalar(
            select(RecoveryRequest).where(
                RecoveryRequest.recovery_request_id == "recover-too-full",
                RecoveryRequest.bag_id == bag_id,
            )
        )
        assert previous is None


@pytest.mark.integration
async def test_recovery_requires_decision_only_when_item_selection_is_needed(db):
    bag_id = uuid.uuid4()
    async with db() as session:
        session.add(
            PlayerState(
                player_id="player",
                bag_slots=0,
                items=[],
                state={},
                updated_at_utc_ms=1,
            )
        )
        session.add(
            LostBag(
                id=bag_id,
                player_id="player",
                base_slots=5,
                items=[{"item_id": str(i), "slot_cost": 1} for i in range(3)],
                created_at_utc_ms=1,
            )
        )
        await session.commit()
    async with db() as session:
        with pytest.raises(DecisionRequiredError):
            await recover_lost_bag_atomically(
                session, bag_id, "player", "recover-ambiguous", lambda: 2
            )
    async with db() as session:
        bag = await session.get(LostBag, bag_id)
        assert bag is not None and bag.recovered_at_utc_ms is None


@pytest.mark.integration
async def test_checkpoint_sequence_replay_and_event_uniqueness(db):
    run_id = await add_run(db)
    first_checkpoint = CheckpointInput(
        seq=1,
        event_id="event-1",
        received_via=ReceivedVia.BUFFERED,
        payload={"opaque": [1, "x"]},
    )
    second_checkpoint = CheckpointInput(
        seq=2,
        event_id="event-2",
        received_via=ReceivedVia.SYNC,
        payload={},
    )
    async with db() as session, session.begin():
        assert (
            await append_checkpoint_batch(
                session, run_id, "player", [first_checkpoint], lambda: 2
            )
            == 1
        )
    async with db() as session, session.begin():
        assert (
            await append_checkpoint_batch(
                session, run_id, "player", [first_checkpoint], lambda: 3
            )
            == 0
        )
    async with db() as session:
        with pytest.raises(CheckpointSequenceError):
            async with session.begin():
                await append_checkpoint_batch(
                    session,
                    run_id,
                    "player",
                    [
                        CheckpointInput(
                            seq=3,
                            event_id="event-3",
                            received_via=ReceivedVia.SYNC,
                            payload={},
                        )
                    ],
                    lambda: 4,
                )
    async with db() as session, session.begin():
        assert (
            await append_checkpoint_batch(
                session, run_id, "player", [second_checkpoint], lambda: 5
            )
            == 1
        )
    async with db() as session:
        with pytest.raises(DuplicateCheckpointError):
            async with session.begin():
                await append_checkpoint_batch(
                    session,
                    run_id,
                    "player",
                    [
                        CheckpointInput(
                            seq=2,
                            event_id="event-1",
                            received_via=ReceivedVia.SYNC,
                            payload={},
                        )
                    ],
                    lambda: 5,
                )


@pytest.mark.integration
async def test_finish_rejects_checkpoint_batch_after_terminal_commit(db):
    run_id = await add_run(db)
    async with db() as session, session.begin():
        await append_checkpoint_batch(
            session,
            run_id,
            "player",
            [
                CheckpointInput(
                    seq=1,
                    event_id="buffered-1",
                    received_via=ReceivedVia.BUFFERED,
                    payload={"raw": "opaque"},
                )
            ],
            lambda: 2,
        )
    await finish(db, run_id, "finish-after-buffer")
    async with db() as session:
        checkpoints = (
            await session.scalars(select(Checkpoint).where(Checkpoint.run_id == run_id))
        ).all()
        assert len(checkpoints) == 1
        assert checkpoints[0].received_via is ReceivedVia.BUFFERED
    async with db() as session:
        with pytest.raises(Exception, match="terminal runs"):
            async with session.begin():
                await append_checkpoint_batch(
                    session,
                    run_id,
                    "player",
                    [
                        CheckpointInput(
                            seq=2,
                            event_id="buffered-2",
                            received_via=ReceivedVia.BUFFERED,
                            payload={},
                        )
                    ],
                    lambda: 3,
                )
