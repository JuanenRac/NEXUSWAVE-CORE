"""NEXUSWAVE-CORE - status of a signal chain and compatibility of schema versions.

The order of the statuses and the compatibility rule come from policy.json.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

POLICY_FILE = Path(__file__).resolve().parent / "policy.json"
VERSION = re.compile(r"([0-9]+)\.([0-9]+)\.([0-9]+)")


def load_policy(path: Path = POLICY_FILE) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _shipped_policy() -> dict[str, Any]:
    """The policy of the package, read once: a status is worked out for every message."""
    return load_policy()


def overall_status(statuses: list[str], policy: dict[str, Any] | None = None) -> str:
    """The most severe status of a chain; an empty chain is unknown."""
    order = (policy or _shipped_policy())["status_severity"]
    if not statuses:
        return "unknown"
    for status in statuses:
        if status not in order:
            raise ValueError(f"unknown status {status!r}")
    return max(statuses, key=order.index)


def chain_status(chain_id: str, stages: list[dict[str, str]]) -> dict[str, Any]:
    """A chain_status message whose overall status is computed from its stages."""
    return {"chain_id": chain_id, "status": overall_status([stage["status"] for stage in stages]), "stages": stages}


def parse_version(text: str) -> tuple[int, int, int]:
    match = VERSION.fullmatch(text) if isinstance(text, str) else None
    if match is None:
        raise ValueError(f"not a version: {text!r}")
    return int(match[1]), int(match[2]), int(match[3])


def compatible(writer: str, reader: str, policy: dict[str, Any] | None = None) -> bool:
    """Whether a reader of one schema version can read what a writer of another produces.

    "same-minor-while-0": while the major version is 0 both must share major and minor;
    from 1.0.0 on, sharing the major version is enough.
    """
    rule = (policy or _shipped_policy())["compatibility"]
    if rule != "same-minor-while-0":
        raise ValueError(f"unknown compatibility rule {rule!r}")
    w_major, w_minor, _ = parse_version(writer)
    r_major, r_minor, _ = parse_version(reader)
    if w_major != r_major:
        return False
    return w_minor == r_minor if w_major == 0 else True
