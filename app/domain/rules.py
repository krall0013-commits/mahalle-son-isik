"""Pure domain validation shared by API, repositories, and workers."""

import math
from typing import TypeGuard


MAX_CHECKPOINTS = 600
MAX_BAG_SLOTS = 8
MAX_TOTAL_DRAIN_REDUCTION = 0.30


class DomainValidationError(ValueError):
    """An input violates a domain invariant."""


def is_strict_integer(value: object) -> TypeGuard[int]:
    return type(value) is int


def require_integer(value: object, name: str, *, minimum: int = 0) -> int:
    if not is_strict_integer(value):
        raise DomainValidationError(f"{name} must be an integer")
    if value < minimum:
        raise DomainValidationError(f"{name} must be at least {minimum}")
    return value


def require_finite_number(value: object, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise DomainValidationError(f"{name} must be a finite number")
    result = float(value)
    if not math.isfinite(result):
        raise DomainValidationError(f"{name} must be a finite number")
    return result


def validate_total_drain_reduction(value: object) -> float:
    reduction = require_finite_number(value, "total_drain_reduction")
    if not 0 <= reduction <= MAX_TOTAL_DRAIN_REDUCTION:
        raise DomainValidationError(
            f"total_drain_reduction must be between 0 and "
            f"{MAX_TOTAL_DRAIN_REDUCTION}"
        )
    return reduction


def validate_bag_slots(value: object) -> int:
    slots = require_integer(value, "bag_slots")
    if slots > MAX_BAG_SLOTS:
        raise DomainValidationError(f"bag_slots must not exceed {MAX_BAG_SLOTS}")
    return slots


def checkpoint_budget_exceeded(checkpoint_count: object) -> bool:
    count = require_integer(checkpoint_count, "checkpoint_count")
    return count > MAX_CHECKPOINTS


def lost_bag_target_slots(base_slots: object) -> int:
    """Return ceil(0.40 * base_slots) without floating-point rounding."""
    slots = require_integer(base_slots, "base_slots")
    return (2 * slots + 4) // 5


def validate_json_document(value: object, path: str = "payload") -> None:
    """Reject non-JSON values and non-finite numbers without imposing event shape."""
    if value is None or isinstance(value, (str, bool)):
        return
    if type(value) is int:
        return
    if isinstance(value, float):
        require_finite_number(value, path)
        return
    if isinstance(value, list):
        for index, item in enumerate(value):
            validate_json_document(item, f"{path}[{index}]")
        return
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                raise DomainValidationError(f"{path} object keys must be strings")
            validate_json_document(item, f"{path}.{key}")
        return
    raise DomainValidationError(f"{path} contains a non-JSON value")
