"""NEXUSWAVE-CORE - the common message envelope.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""

from __future__ import annotations

import uuid
from typing import Any

from nexuswave_core import SCHEMA_VERSION
from nexuswave_core.contracts import validate


def make_envelope(msg_type: str, source: str, payload: dict[str, Any], timestamp_ms: int) -> dict[str, Any]:
    """Builds a message and refuses to build one that the contract would reject."""
    message = {"schema_version": SCHEMA_VERSION, "msg_type": msg_type, "msg_id": str(uuid.uuid4()),
               "timestamp_ms": timestamp_ms, "source": source, "payload": payload}
    problems = validate("envelope", message)
    if problems:
        raise ValueError("; ".join(problems))
    return message


def is_expired(message: dict[str, Any], now_ms: int) -> bool:
    """A message without `expires_ms` does not expire. One whose value is not a whole number is taken as expired, so an
    order with a limit that cannot be read is never carried out."""
    if "expires_ms" not in message:
        return False
    expires = message["expires_ms"]
    return type(expires) is not int or now_ms >= expires
