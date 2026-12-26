"""NEXUSWAVE-CORE - the mark at the end of a message whose readings are simulated.

Whoever writes a message ends it with `SIMULATED_MARK`; whoever shows it takes the mark off and says "simulated" in its own
language. The older form in round brackets is read too, and never written.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""

from __future__ import annotations

SIMULATED_MARK = "[simulated]"
READ_MARKS = (SIMULATED_MARK, "(simulated)")


def split_simulated(message: str) -> tuple[str, bool]:
    """(the message without its mark, whether it had one)."""
    text = message.strip()
    for mark in READ_MARKS:
        if text.endswith(mark):
            return text[:-len(mark)].rstrip(), True
    return text, False


def mark_simulated(message: str, limit: int = 256) -> str:
    """The message with the mark, once, cut so that the whole stays within `limit` characters."""
    text, _ = split_simulated(message)
    if not text:
        return SIMULATED_MARK
    return f"{text[:limit - len(SIMULATED_MARK) - 1].rstrip()} {SIMULATED_MARK}"
