"""NEXUSWAVE-CORE - the catalogue of alarm codes, with a title and an action in eight languages.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

CATALOGUE_FILE = Path(__file__).resolve().parent / "alarm_codes.json"
LANGUAGES = ("en", "es", "de", "fr", "it", "ja", "zh", "pt")


@lru_cache(maxsize=1)
def catalogue() -> dict[str, Any]:
    """code -> {"severity": ..., "text": {language: {"title": ..., "action": ...}}}."""
    return json.loads(CATALOGUE_FILE.read_text(encoding="utf-8"))


def alarm_text(code: str, language: str = "en") -> tuple[str, str]:
    """(title, action) of a code; an unknown language is English and an unknown code is the code itself."""
    entry = catalogue().get(code)
    if entry is None:
        return code, ""
    text = entry["text"].get(language, entry["text"]["en"])
    return text["title"], text["action"]
