import pytest

from app.echo import cache_echo, get_cached_echo


@pytest.mark.integration
async def test_echo_cache_round_trip(redis):
    await cache_echo(redis, "echo-1", {"item": "lamp", "drain": "0.1"})
    assert await get_cached_echo(redis, "echo-1") == {
        "item": "lamp",
        "drain": "0.1",
    }
