import pytest

from app.domain.idempotency import canonical_json, canonical_request_hash
from app.domain.rules import DomainValidationError


def test_canonical_json_is_stable_across_object_key_order():
    first = {"z": [1, "é"], "a": {"b": True}}
    second = {"a": {"b": True}, "z": [1, "é"]}
    assert canonical_json(first) == canonical_json(second)
    assert canonical_request_hash(first) == canonical_request_hash(second)


@pytest.mark.parametrize("value", [float("nan"), float("inf"), -float("inf")])
def test_canonical_json_rejects_non_finite_values(value):
    with pytest.raises(DomainValidationError):
        canonical_request_hash({"value": value})
