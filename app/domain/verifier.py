"""Verification outcomes; no unfinished event-schema assumptions live here."""

from enum import StrEnum


class VerificationStatus(StrEnum):
    VERIFIED = "VERIFIED"
    UNVERIFIED = "UNVERIFIED"
    REJECTED = "REJECTED"


class RunStatus(StrEnum):
    ACTIVE = "ACTIVE"
    EXTRACTED = "EXTRACTED"
    COLLAPSED = "COLLAPSED"
    EXPIRED = "EXPIRED"


def terminal_verification_status(status: RunStatus) -> VerificationStatus | None:
    if status is RunStatus.ACTIVE:
        return None
    return VerificationStatus.UNVERIFIED
