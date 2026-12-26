"""NEXUSWAVE-CORE - what the reason codes of the main and backup chain mean, in eight languages.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

REASONS_FILE = Path(__file__).resolve().parent / "redundancy_reasons.json"


@lru_cache(maxsize=1)
def reasons() -> dict[str, dict[str, str]]:
    """code -> {language: text}."""
    return json.loads(REASONS_FILE.read_text(encoding="utf-8"))


def reason_text(code: str, language: str = "en") -> str:
    """The text of one code; an unknown language is English and an unknown code is the code itself."""
    entry = reasons().get(code)
    if entry is None:
        return code
    return entry.get(language, entry["en"])


def describe(reason: str, language: str = "en") -> str:
    """The text of the `reason` of a redundancy event, which may join several codes with commas."""
    return ", ".join(reason_text(code, language) for code in reason.split(",") if code)
