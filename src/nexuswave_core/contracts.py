"""NEXUSWAVE-CORE - validation of messages against the schemas.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

SCHEMA_DIR = Path(__file__).resolve().parent / "schemas"
TYPES = {"object": dict, "array": list, "string": str, "integer": int, "boolean": bool}
# The only keywords this checker applies; a schema that uses any other is refused so that no rule is skipped in silence.
KEYWORDS = {"$id", "$schema", "title", "description", "type", "required", "properties", "additionalProperties", "enum",
            "pattern", "minimum", "items"}


class SchemaError(ValueError):
    """The schema itself uses something this checker does not implement."""


@lru_cache(maxsize=None)
def load_schema(name: str) -> dict[str, Any]:
    return json.loads((SCHEMA_DIR / f"{name}.schema.json").read_text(encoding="utf-8"))


def _errors(value: Any, schema: dict[str, Any], where: str) -> list[str]:
    unknown = set(schema) - KEYWORDS
    if unknown:
        raise SchemaError(f"unsupported keywords: {', '.join(sorted(unknown))}")
    kind = schema.get("type")
    if kind and (not isinstance(value, TYPES[kind]) or (kind == "integer" and isinstance(value, bool))):
        return [f"{where}: expected {kind}"]
    found: list[str] = []
    if "enum" in schema and value not in schema["enum"]:
        found.append(f"{where}: {value!r} is not allowed")
    if "pattern" in schema and not re.fullmatch(schema["pattern"], value):
        found.append(f"{where}: does not match {schema['pattern']}")
    if "minimum" in schema and value < schema["minimum"]:
        found.append(f"{where}: below {schema['minimum']}")
    if kind == "object":
        properties = schema.get("properties", {})
        found += [f"{where}.{key}: missing" for key in schema.get("required", []) if key not in value]
        for key, item in value.items():
            if key in properties:
                found += _errors(item, properties[key], f"{where}.{key}")
            elif schema.get("additionalProperties") is False:
                found.append(f"{where}.{key}: unknown field")
    if kind == "array" and "items" in schema:
        for index, item in enumerate(value):
            found += _errors(item, schema["items"], f"{where}[{index}]")
    return found


def validate(name: str, value: Any) -> list[str]:
    """Returns the problems of a value against the named schema; empty means accepted."""
    return _errors(value, load_schema(name), name)
