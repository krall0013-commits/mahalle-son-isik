"""All-or-nothing LostBag recovery transaction primitives."""

import uuid
from collections.abc import Callable
from typing import Any

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import LostBag, PlayerState, RecoveryRequest
from app.domain.clock import system_clock_ms
from app.domain.idempotency import canonical_request_hash
from app.domain.rules import MAX_BAG_SLOTS, lost_bag_target_slots

Clock = Callable[[], int]


class RecoveryUnavailableError(RuntimeError):
    pass


class DecisionRequiredError(RuntimeError):
    pass


class InsufficientBagCapacityError(RuntimeError):
    pass


class LostBagNotFoundError(LookupError):
    pass


class AlreadyRecoveredError(RuntimeError):
    pass


async def recover_lost_bag_atomically(
    session: AsyncSession,
    lost_bag_id: uuid.UUID,
    player_id: str,
    recovery_request_id: str,
    clock: Clock = system_clock_ms,
) -> dict[str, Any]:
    request_hash = canonical_request_hash(
        {"lost_bag_id": str(lost_bag_id), "player_id": player_id}
    )
    now = clock()

    async with session.begin():
        await session.execute(
            text("SELECT pg_advisory_xact_lock(hashtextextended(:request_key, 0))"),
            {"request_key": f"{recovery_request_id}:{lost_bag_id}"},
        )
        previous = await session.scalar(
            select(RecoveryRequest).where(
                RecoveryRequest.recovery_request_id == recovery_request_id,
                RecoveryRequest.lost_bag_id == lost_bag_id,
            )
        )
        if previous is not None:
            if (
                previous.canonical_request_hash != request_hash
                or previous.lost_bag_id != lost_bag_id
            ):
                raise ValueError("IDEMPOTENCY_KEY_CONFLICT")
            return previous.response

        # Required lock order: PlayerState, then LostBag.
        player = await session.scalar(
            select(PlayerState)
            .where(PlayerState.player_id == player_id)
            .with_for_update()
        )
        bag = await session.scalar(
            select(LostBag)
            .where(LostBag.id == lost_bag_id, LostBag.player_id == player_id)
            .with_for_update()
        )
        if bag is None:
            raise LostBagNotFoundError("LostBag not found")
        if bag.recovered_at_utc_ms is not None:
            raise AlreadyRecoveredError("ALREADY_RECOVERED")
        if player is None:
            raise LostBagNotFoundError("PlayerState not found")

        if any(not isinstance(item, dict) for item in bag.items):
            raise RecoveryUnavailableError("LostBag contains an invalid item record")
        if any(not isinstance(item, dict) for item in player.items):
            raise RecoveryUnavailableError(
                "PlayerState contains an invalid item record"
            )

        # MEMORY items do not contribute to the contractual slot-loss basis.
        base_slots = 0
        recovered_slot_cost = 0
        for item in bag.items:
            is_memory = (
                item.get("is_memory") is True
                or item.get("kind") == "MEMORY"
                or item.get("type") == "MEMORY"
            )
            if is_memory:
                continue
            slot_cost = item.get("slot_cost")
            if type(slot_cost) is not int or slot_cost < 1:
                raise RecoveryUnavailableError(
                    "LostBag item has an invalid slot_cost"
                )
            base_slots += slot_cost
            recovered_slot_cost += slot_cost

        target_slots = lost_bag_target_slots(base_slots)
        if recovered_slot_cost > target_slots:
            raise DecisionRequiredError(
                "LostBag item selection by slot_cost requires a product decision"
            )
        if player.bag_slots + recovered_slot_cost > MAX_BAG_SLOTS:
            raise InsufficientBagCapacityError("INSUFFICIENT_BAG_CAPACITY")

        player.items = [*player.items, *bag.items]
        player.bag_slots += recovered_slot_cost
        player.updated_at_utc_ms = now
        bag.recovered_at_utc_ms = now
        response = {
            "lost_bag_id": str(lost_bag_id),
            "recovered_at_utc_ms": now,
            "recovered_item_count": len(bag.items),
            "bag_slots": player.bag_slots,
        }
        session.add(
            RecoveryRequest(
                recovery_request_id=recovery_request_id,
                lost_bag_id=lost_bag_id,
                canonical_request_hash=request_hash,
                response=response,
                created_at_utc_ms=now,
            )
        )
        await session.flush()
        return response
