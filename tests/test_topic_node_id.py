"""NEXUSWAVE-CORE - topic names accept only well-formed node identifiers.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from nexuswave_core.topics import topic


class TopicNodeIdTest(unittest.TestCase):
    def test_line_breaks_and_foreign_characters_are_refused(self):
        for bad in ("mpx-1\n", "\nmpx-1", "mpx\n1", "mpx 1", "MPX-1", "mpx_1", "mpx.1", "mpx\t1",
                    "mpx-1\x00", "mpx\u00e9", "\u0661", "mpx-1\r"):
            with self.assertRaises(ValueError, msg=repr(bad)):
                topic(bad, "state.heartbeat")

    def test_non_strings_are_refused(self):
        for bad in (None, 1, b"mpx-1"):
            with self.assertRaises(ValueError, msg=repr(bad)):
                topic(bad, "state.heartbeat")

    def test_well_formed_ids_still_work(self):
        for good in ("mpx-1", "a", "0", "node-audio-processor-12", "-"):
            self.assertEqual(topic(good, "state.heartbeat"), f"nexuswave/{good}/state/heartbeat")


if __name__ == "__main__":
    unittest.main()
