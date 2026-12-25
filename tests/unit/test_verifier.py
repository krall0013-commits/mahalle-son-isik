import pytest

from app.domain.verifier import (
    RunStatus,
    VerificationStatus,
    terminal_verification_status,
)


def test_active_has_no_verification_status():
    assert terminal_verification_status(RunStatus.ACTIVE) is None


@pytest.mark.parametrize(
    "status",
    [RunStatus.EXTRACTED, RunStatus.COLLAPSED, RunStatus.EXPIRED],
)
def test_terminal_status_is_independent(status):
    assert terminal_verification_status(status) is VerificationStatus.UNVERIFIED
