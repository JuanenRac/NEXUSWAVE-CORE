"""NEXUSWAVE-CORE - every reason of the main and backup chain has a text.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from nexuswave_core.alarms import LANGUAGES
from nexuswave_core.reasons import describe, reason_text, reasons
from nexuswave_core.redundancy import LegObservation, RedundancyController


class ReasonsTest(unittest.TestCase):
    def test_every_code_has_the_eight_languages(self):
        for code, entry in reasons().items():
            with self.subTest(code):
                self.assertEqual(sorted(entry), sorted(LANGUAGES))
                self.assertTrue(all(entry.values()))

    def test_every_reason_the_controller_writes_is_known(self):
        chain = RedundancyController("program", 0)
        now = 0
        seen = []
        for link, status, level in (("up", "ok", -10.0), ("lost", "fault", -90.0), ("degraded", "degraded", -90.0),
                                    ("unknown", "unknown", None)):
            for _ in range(20):
                now += 1000
                for leg in ("main", "backup"):
                    chain.observe(leg, LegObservation(now, link, status, level, True), now)
                chain.peer_report("other", "backup", now, now)
                chain.evaluate(now)
                seen += [reason for leg in chain.status(now)["legs"] for reason in leg["reasons"]]
        chain.select("backup", "person", now)
        chain.release("person", now)
        chain.unlock("person", now)
        seen += [code for event in chain.events() for code in event["reason"].split(",")]
        seen += ["main_recovered", "too_many_switches", "flapping", "stale", "no_data"]
        self.assertIn("split_brain", seen)
        self.assertEqual(sorted({code for code in seen if code not in reasons()}), [])

    def test_unknown_code_language_and_joined_reason(self):
        self.assertEqual(reason_text("nothing_like_this"), "nothing_like_this")
        self.assertEqual(reason_text("stale", "xx"), reason_text("stale"))
        self.assertEqual(describe("failed,link_lost", "es"), "Con fallo, Enlace perdido")
        self.assertEqual(describe(""), "")


if __name__ == "__main__":
    unittest.main()
