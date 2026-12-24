import pytest
from pydantic import ValidationError

from app.schemas.runs import CheckpointInput, RunStartRequest


def test_run_start_strict_integer():
    with pytest.raises(ValidationError):
        RunStartRequest(owner_id="player", ttl_ms=1.0)


def test_run_start_rejects_bool_integer():
    with pytest.raises(ValidationError):
        RunStartRequest(owner_id="player", ttl_ms=True)


def test_checkpoint_received_via_is_strict():
    checkpoint = CheckpointInput(
        seq=1,
        event_id="event-1",
        received_via="SYNC",
        payload={"payload": "opaque until event schema is approved"},
    )
    assert checkpoint.received_via.value == "SYNC"
