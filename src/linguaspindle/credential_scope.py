"""Validation for opaque Provider credential-routing scopes."""

from __future__ import annotations

import re
import uuid

from .errors import ErrorCode, LinguaError

CREDENTIAL_SCOPE_HEADER = "X-LinguaSpindle-Credential-Scope"
JOB_ID_HEADER = "X-LinguaSpindle-Job-ID"
CREDENTIAL_SCOPE_PATTERN = r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"
_CREDENTIAL_SCOPE_RE = re.compile(CREDENTIAL_SCOPE_PATTERN)


def normalize_credential_scope(value: str | None) -> str | None:
    """Return a canonical UUID4 scope or reject unsafe/ambiguous values."""

    if value is None:
        return None
    if not isinstance(value, str) or _CREDENTIAL_SCOPE_RE.fullmatch(value) is None:
        raise LinguaError(
            ErrorCode.CONFIGURATION,
            "Provider credential scope must be a canonical UUID4 string",
        )
    parsed = uuid.UUID(value)
    if parsed.version != 4 or str(parsed) != value:  # pragma: no cover - regex is defensive too
        raise LinguaError(
            ErrorCode.CONFIGURATION,
            "Provider credential scope must be a canonical UUID4 string",
        )
    return value


__all__ = [
    "CREDENTIAL_SCOPE_HEADER",
    "CREDENTIAL_SCOPE_PATTERN",
    "JOB_ID_HEADER",
    "normalize_credential_scope",
]
