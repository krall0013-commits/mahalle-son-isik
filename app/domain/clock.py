"""Injectable epoch-millisecond clock."""

from collections.abc import Callable
from time import time_ns

Clock = Callable[[], int]


def system_clock_ms() -> int:
    return time_ns() // 1_000_000
