import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.domain.rules import (
    DomainValidationError,
    checkpoint_budget_exceeded,
    lost_bag_target_slots,
    require_integer,
    validate_bag_slots,
    validate_json_document,
    validate_total_drain_reduction,
)


@pytest.mark.parametrize("value", [True, False, 1.0, "1", None, float("nan")])
def test_require_integer_rejects_non_integers(value):
    with pytest.raises(DomainValidationError):
        require_integer(value, "count")


@pytest.mark.parametrize("value", [float("nan"), float("inf"), -float("inf"), True])
def test_finite_reduction_rejects_invalid_numbers(value):
    with pytest.raises(DomainValidationError):
        validate_total_drain_reduction(value)


@given(st.floats(min_value=0.0, max_value=0.30, allow_nan=False, allow_infinity=False))
def test_drain_reduction_property(value):
    assert validate_total_drain_reduction(value) == value


def test_checkpoint_600_allowed_601_rejected():
    assert not checkpoint_budget_exceeded(600)
    assert checkpoint_budget_exceeded(601)


@pytest.mark.parametrize(
    ("base_slots", "target"),
    [(0, 0), (1, 1), (2, 1), (5, 2), (8, 4)],
)
def test_lost_bag_target_slots(base_slots, target):
    assert lost_bag_target_slots(base_slots) == target


def test_bag_slot_hard_cap():
    assert validate_bag_slots(8) == 8
    with pytest.raises(DomainValidationError):
        validate_bag_slots(9)


def test_json_validation_rejects_nan_nested():
    with pytest.raises(DomainValidationError):
        validate_json_document({"nested": [float("nan")]})
