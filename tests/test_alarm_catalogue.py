"""NEXUSWAVE-CORE - the alarm catalogue is complete in the eight languages.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from nexuswave_core.alarms import LANGUAGES, alarm_text, catalogue
from nexuswave_core.contracts import load_schema


class AlarmCatalogueTest(unittest.TestCase):
    def test_every_code_has_a_valid_severity_and_every_language(self):
        severities = load_schema("alarm")["properties"]["severity"]["enum"]
        self.assertTrue(catalogue())
        for code, entry in catalogue().items():
            with self.subTest(code):
                self.assertRegex(code, re.compile(r"^[a-z0-9_]{1,64}$"))
                self.assertIn(entry["severity"], severities)
                self.assertEqual(sorted(entry["text"]), sorted(LANGUAGES))
                for language in LANGUAGES:
                    self.assertTrue(all(alarm_text(code, language)), language)

    def test_the_documentation_lists_every_code(self):
        text = (ROOT / "docs" / "ALARM_CODES.md").read_text(encoding="utf-8")
        for code, entry in catalogue().items():
            self.assertIn(f"| `{code}` | {entry['severity']} | {entry['text']['en']['title']} |", text)

    def test_the_alarms_of_the_nodes_are_listed_with_their_severity(self):
        expected = {"rds_emergency_warning": "critical", "audio_stream_lost": "warning",
                    "audio_path_a_down": "warning", "audio_path_b_down": "warning"}
        for code, severity in expected.items():
            with self.subTest(code):
                self.assertEqual(catalogue()[code]["severity"], severity)
                self.assertNotEqual(alarm_text(code, "es"), alarm_text(code, "en"))

    def test_unknown_code_and_language(self):
        self.assertEqual(alarm_text("nothing_like_this"), ("nothing_like_this", ""))
        self.assertEqual(alarm_text("level_silence", "xx"), alarm_text("level_silence", "en"))


if __name__ == "__main__":
    unittest.main()
