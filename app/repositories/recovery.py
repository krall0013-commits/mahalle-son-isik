"""All-or-nothing LostBag recovery transaction primitives."""

import uuid
from collections.abc import Callable

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import LostBag, PlayerState
from app.domain.clock import system_clock_ms

Clock = Callable[[], int]


class RecoveryUnavailableError(RuntimeError):
    pass


class LostBagNotFoundError(LookupError):
    pass


class AlreadyRecoveredError(RuntimeError):
    pass


async def recover_lost_bag_atomically(
    session: AsyncSession,
    lost_bag_id: uuid.UUID,
    player_id: str,
    clock: Clock = system_clock_ms,
) -> None:
    """Lock PlayerState then LostBag and avoid any mutation on failure.

    Item-selection behavior is intentionally not implemented: the product decision
    for exceeding the target slot count has not been approved.
    """
    async with session.begin():
        player = await session.scalar(
            select(PlayerState)
            .where(PlayerState.player_id == player_id)
            .with_for_update()
        )
        bag = await session.scalar(
            select(LostBag)
            .where(
                LostBag.id == lost_bag_id,
                LostBag.player_id == player_id,
            )
            .with_for_update()
        )
        if bag is None:
            raise LostBagNotFoundError("LostBag not found")
        if bag.recovered_at_utc_ms is not None:
            raise AlreadyRecoveredError("LostBag already recovered")
        if player is None:
            raise LostBagNotFoundError("PlayerState not found")
        raise RecoveryUnavailableError(
            "LostBag item selection behavior requires a product decision"
        )
