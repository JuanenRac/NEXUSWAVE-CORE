"""NEXUSWAVE-CORE - bounds: an expiry that cannot be read, the reports of other controllers and the policy file.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from nexuswave_core import chain
from nexuswave_core.envelope import is_expired
from nexuswave_core.redundancy import MAX_PEER_NAME, MAX_PEERS, RedundancyController


class ExpiryTest(unittest.TestCase):
    def test_no_limit_does_not_expire(self):
        self.assertFalse(is_expired({}, 10**15))

    def test_the_limit_itself_has_expired(self):
        self.assertFalse(is_expired({"expires_ms": 100}, 99))
        self.assertTrue(is_expired({"expires_ms": 100}, 100))

    def test_a_limit_that_cannot_be_read_is_expired(self):
        for bad in (None, "100", 100.5, True, [], {}):
            self.assertTrue(is_expired({"expires_ms": bad}, 0), repr(bad))


class PeerBoundsTest(unittest.TestCase):
    def controller(self):
        return RedundancyController("fm", 0, controller_id="me")

    def test_names_are_checked(self):
        controller = self.controller()
        for bad in ("", "x" * (MAX_PEER_NAME + 1), None, 5):
            with self.assertRaises(ValueError):
                controller.peer_report(bad, "main", 1, 1)
        controller.peer_report("x" * MAX_PEER_NAME, "main", 1, 1)

    def test_the_reports_kept_are_bounded_and_the_oldest_agreeing_one_goes(self):
        controller = self.controller()
        for index in range(MAX_PEERS * 4):
            controller.peer_report(f"peer-{index}", "main", index, index)
        self.assertEqual(len(controller._peers), MAX_PEERS)
        self.assertNotIn("peer-0", controller._peers)
        self.assertIn(f"peer-{MAX_PEERS * 4 - 1}", controller._peers)

    def test_a_disagreement_is_never_pushed_out(self):
        controller = self.controller()
        controller.peer_report("other", "backup", 1, 1)
        for index in range(MAX_PEERS * 2):
            controller.peer_report(f"peer-{index}", "main", 2 + index, 2 + index)
        self.assertEqual(controller._peers["other"], ("backup", 1))
        controller.evaluate(100)
        controller.evaluate(100 + controller.config.split_after_ms)
        self.assertIn("split_brain", controller.locks)

    def test_all_disagreeing_keeps_those(self):
        controller = self.controller()
        for index in range(MAX_PEERS + 3):
            controller.peer_report(f"peer-{index}", "backup", index, index)
        self.assertEqual(len(controller._peers), MAX_PEERS)
        self.assertNotIn(f"peer-{MAX_PEERS}", controller._peers)


class PolicyTest(unittest.TestCase):
    def test_the_shipped_policy_is_read_once(self):
        chain._shipped_policy.cache_clear()
        with mock.patch.object(chain, "load_policy", wraps=chain.load_policy) as load:
            for _ in range(20):
                chain.overall_status(["ok", "fault"])
                chain.compatible("0.0.1", "0.0.2")
        self.assertEqual(load.call_count, 1)


if __name__ == "__main__":
    unittest.main()
