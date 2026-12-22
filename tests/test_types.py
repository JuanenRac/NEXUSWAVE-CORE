"""NEXUSWAVE-CORE - tests of the generated TypeScript types.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import make_types


class GeneratedTypesTest(unittest.TestCase):
    def test_the_file_matches_the_schemas(self):
        self.assertEqual(make_types.OUTPUT.read_text(encoding="utf-8"), make_types.render())

    def test_every_schema_has_a_type(self):
        text = make_types.render()
        for path in make_types.SCHEMA_DIR.glob("*.schema.json"):
            name = make_types.type_name(path.name.removesuffix(".schema.json"))
            self.assertIn(f"export type {name} = ", text)

    def test_required_optional_and_open_objects(self):
        schema = {"type": "object", "required": ["a"], "additionalProperties": False,
                  "properties": {"a": {"type": "integer"}, "b": {"type": "array", "items": {"enum": ["x", "y"]}}}}
        self.assertEqual(make_types.type_of(schema, ""), '{\n  a: number;\n  b?: ("x" | "y")[];\n}')
        self.assertEqual(make_types.type_of({"type": "object"}, ""), "Record<string, unknown>")
        del schema["additionalProperties"]
        self.assertIn("[key: string]: unknown;", make_types.type_of(schema, ""))


if __name__ == "__main__":
    unittest.main()
