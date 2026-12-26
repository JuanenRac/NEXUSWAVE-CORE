"""NEXUSWAVE-CORE - the languages a station may have for the names of days and months and for its decimal mark.

These are not the languages of the screens, which are eight. Only languages of the Latin alphabet can be written with the
characters of RDS; for the others (`in_rds` false) a station writes the English names.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

LANGUAGES_FILE = Path(__file__).resolve().parent / "station_languages.json"


@lru_cache(maxsize=1)
def station_languages() -> tuple[dict[str, Any], ...]:
    """Each with `code`, `name` (written in that language), `decimal_comma` and `in_rds`."""
    return tuple(json.loads(LANGUAGES_FILE.read_text(encoding="utf-8")))


def station_language(code: str) -> dict[str, Any]:
    """The entry of a code; an unknown one is English."""
    entries = station_languages()
    return next((entry for entry in entries if entry["code"] == code), entries[0])
