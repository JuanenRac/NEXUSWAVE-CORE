"""NEXUSWAVE-CORE - conformance of the schemas.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from nexuswave_core.contracts import validate
from nexuswave_core.envelope import is_expired, make_envelope
from nexuswave_core.topics import topic


class ConformanceTest(unittest.TestCase):
    def test_accepted_and_rejected_examples(self):
        for path in sorted((ROOT / "conformance").glob("*/*.json")):
            with self.subTest(path.name):
                problems = validate(path.name.split(".")[0], json.loads(path.read_text(encoding="utf-8")))
                self.assertEqual(not problems, path.parent.name == "accept", problems)

    def test_envelope_and_topic(self):
        message = make_envelope("state.heartbeat", "mpx-1", {}, 5)
        self.assertFalse(is_expired(message, 10))
        self.assertEqual(topic("mpx-1", "state.heartbeat"), "nexuswave/mpx-1/state/heartbeat")
        with self.assertRaises(ValueError):
            make_envelope("unknown", "mpx-1", {}, 5)
        with self.assertRaises(ValueError):
            topic("a/b", "state.heartbeat")


if __name__ == "__main__":
    unittest.main()
