"""Redis accelerator for Echo; PostgreSQL remains authoritative."""

from collections.abc import Awaitable, Mapping
from typing import Any, cast

from redis.asyncio import Redis


async def cache_echo(redis: Redis, echo_id: str, payload: Mapping[str, Any]) -> None:
    mapping = {str(key): str(value) for key, value in payload.items()}
    await cast(Awaitable[Any], redis.hset(f"echo:{echo_id}", mapping=mapping))


async def get_cached_echo(redis: Redis, echo_id: str) -> dict[str, str]:
    raw = await cast(Awaitable[dict[Any, Any]], redis.hgetall(f"echo:{echo_id}"))
    return {
        (key.decode() if isinstance(key, bytes) else str(key)): (
            value.decode() if isinstance(value, bytes) else str(value)
        )
        for key, value in raw.items()
    }
