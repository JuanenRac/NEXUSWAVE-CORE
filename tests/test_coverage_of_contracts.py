"""NEXUSWAVE-CORE - every contract has examples and is documented.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from nexuswave_core.contracts import SCHEMA_DIR, validate

NAMES = sorted(path.name.split(".")[0] for path in SCHEMA_DIR.glob("*.schema.json"))


class ContractCoverageTest(unittest.TestCase):
    def test_every_schema_has_accepted_and_rejected_examples(self):
        for name in NAMES:
            for folder in ("accept", "reject"):
                with self.subTest(schema=name, folder=folder):
                    self.assertTrue(list((ROOT / "conformance" / folder).glob(f"{name}.*.json")))

    def test_every_required_field_is_really_required(self):
        for path in sorted((ROOT / "conformance" / "accept").glob("*.json")):
            name = path.name.split(".")[0]
            schema = json.loads((SCHEMA_DIR / f"{name}.schema.json").read_text(encoding="utf-8"))
            example = json.loads(path.read_text(encoding="utf-8"))
            for field in schema["required"]:
                with self.subTest(example=path.name, field=field):
                    self.assertTrue(validate(name, {key: value for key, value in example.items() if key != field}))

    def test_the_documentation_names_every_contract_and_channel(self):
        text = (ROOT / "docs" / "CONTRACTS.md").read_text(encoding="utf-8")
        channels = json.loads((SCHEMA_DIR / "envelope.schema.json").read_text(encoding="utf-8"))
        for name in [*NAMES, *channels["properties"]["msg_type"]["enum"]]:
            with self.subTest(name):
                self.assertIn(f"`{name}`", text)


if __name__ == "__main__":
    unittest.main()
