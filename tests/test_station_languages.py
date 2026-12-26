"""NEXUSWAVE-CORE - the list of station languages.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from nexuswave_core.alarms import LANGUAGES
from nexuswave_core.languages import station_language, station_languages


class StationLanguagesTest(unittest.TestCase):
    def test_codes_are_unique_named_and_include_the_languages_of_the_screens(self):
        codes = [entry["code"] for entry in station_languages()]
        self.assertEqual(len(codes), len(set(codes)))
        self.assertTrue(all(entry["name"] for entry in station_languages()))
        self.assertTrue({"pt-PT" if code == "pt" else code for code in LANGUAGES} <= set(codes))

    def test_only_latin_alphabets_are_written_in_rds_and_an_unknown_code_is_english(self):
        self.assertEqual([e["code"] for e in station_languages() if not e["in_rds"]], ["ja", "zh"])
        self.assertEqual(station_language("xx")["code"], "en")
        self.assertTrue(station_language("pl")["decimal_comma"])


if __name__ == "__main__":
    unittest.main()
