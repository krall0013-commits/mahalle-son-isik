"""Canonical request serialization and SHA-256 request fingerprints."""

import hashlib
import json
from typing import Any

from app.domain.rules import validate_json_document


def canonical_json(value: Any) -> bytes:
    validate_json_document(value)
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")


def canonical_request_hash(value: Any) -> str:
    return hashlib.sha256(canonical_json(value)).hexdigest()
