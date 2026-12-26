"""NEXUSWAVE-CORE - the mark of simulated messages.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from nexuswave_core.marks import SIMULATED_MARK, mark_simulated, split_simulated


class MarksTest(unittest.TestCase):
    def test_both_forms_are_read_and_one_is_written(self):
        self.assertEqual(split_simulated("level_dbfs -70 [simulated]"), ("level_dbfs -70", True))
        self.assertEqual(split_simulated("no packets on path b (simulated)"), ("no packets on path b", True))
        self.assertEqual(split_simulated("level_dbfs -70"), ("level_dbfs -70", False))
        self.assertEqual(mark_simulated("no packets on path b (simulated)"), "no packets on path b [simulated]")
        self.assertEqual(mark_simulated("x [simulated]"), "x [simulated]")
        self.assertEqual(mark_simulated(""), SIMULATED_MARK)

    def test_the_whole_stays_within_the_limit(self):
        marked = mark_simulated("a" * 400)
        self.assertEqual(len(marked), 256)
        self.assertTrue(marked.endswith(SIMULATED_MARK))


if __name__ == "__main__":
    unittest.main()
