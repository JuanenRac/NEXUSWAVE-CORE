"""NEXUSWAVE-CORE - checks messages written by a node or a service against the contract.

    python -m nexuswave_core.check messages.jsonl        one message per line; "-" or nothing reads the standard input

A message is checked as an envelope and its payload as what its channel carries. Each problem is printed with its line;
the exit code is 1 when there is any, and when no message was read.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Iterable
from typing import Any

from nexuswave_core.contracts import validate

# The schema of the payload of each channel that has one.
PAYLOADS = {
    "audio.source.status": "telemetry",
    "audio.processing.status": "telemetry",
    "audio.mpx.status": "telemetry",
    "transmitter.status": "telemetry",
    "node.alarm.event": "alarm",
    "node.command": "command",
    "node.capabilities.report": "capabilities",
    "node.health.report": "health",
    "node.config.apply": "config",
}
MAX_LINE = 64 * 1024


def message_problems(message: Any) -> list[str]:
    """What is wrong with one message; empty means accepted. A channel without a payload schema has its envelope checked."""
    problems = validate("envelope", message)
    if problems:
        return problems
    schema = PAYLOADS.get(message["msg_type"])
    return [] if schema is None else validate(schema, message["payload"])


def check_lines(lines: Iterable[str]) -> tuple[int, list[str]]:
    """(messages read, problems), each problem starting with the number of its line."""
    count, found = 0, []
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        count += 1
        if len(line) > MAX_LINE:
            found.append(f"line {number}: longer than {MAX_LINE} characters")
            continue
        try:
            message = json.loads(line, parse_constant=lambda name: (_ for _ in ()).throw(ValueError(name)))
        except (ValueError, RecursionError):
            found.append(f"line {number}: not JSON")
            continue
        found += [f"line {number}: {problem}" for problem in message_problems(message)]
    return count, found


def main(argv: list[str] | None = None) -> int:
    arguments = sys.argv[1:] if argv is None else argv
    if len(arguments) > 1 or arguments[:1] == ["--help"]:
        print("usage: python -m nexuswave_core.check [FILE|-]")
        return 0 if arguments[:1] == ["--help"] else 2
    try:
        if arguments and arguments[0] != "-":
            with open(arguments[0], encoding="utf-8") as source:
                count, found = check_lines(source)
        else:
            count, found = check_lines(sys.stdin)
    except (OSError, UnicodeDecodeError) as error:
        print(f"cannot read: {error}", file=sys.stderr)
        return 2
    for problem in found:
        print(problem)
    print(f"messages: {count}, problems: {len(found)}")
    return 1 if found or not count else 0


if __name__ == "__main__":
    sys.exit(main())
