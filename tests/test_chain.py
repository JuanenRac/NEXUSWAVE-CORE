"""NEXUSWAVE-CORE - tests of the chain status and of the version compatibility.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from nexuswave_core import SCHEMA_VERSION
from nexuswave_core.chain import chain_status, compatible, load_policy, overall_status, parse_version
from nexuswave_core.contracts import validate


class ChainTest(unittest.TestCase):
    def test_overall_status_is_the_most_severe(self):
        self.assertEqual(overall_status(["ok", "ok"]), "ok")
        self.assertEqual(overall_status(["ok", "unknown"]), "unknown")
        self.assertEqual(overall_status(["ok", "unknown", "degraded"]), "degraded")
        self.assertEqual(overall_status(["degraded", "fault", "ok"]), "fault")

    def test_empty_chain_is_unknown(self):
        self.assertEqual(overall_status([]), "unknown")

    def test_unknown_status_is_refused(self):
        with self.assertRaises(ValueError):
            overall_status(["ok", "broken"])

    def test_order_comes_from_the_policy(self):
        policy = {"status_severity": ["fault", "ok"], "compatibility": "same-minor-while-0"}
        self.assertEqual(overall_status(["ok", "fault"], policy), "ok")

    def test_built_message_is_accepted(self):
        stages = [{"node_id": "ap-1", "role": "audio-processor", "status": "ok"},
                  {"node_id": "mpx-1", "role": "ip-mpx", "status": "fault"}]
        message = chain_status("fm-main", stages)
        self.assertEqual(message["status"], "fault")
        self.assertEqual(validate("chain_status", message), [])

    def test_policy_lists_every_status_of_the_schema(self):
        from nexuswave_core.contracts import load_schema

        allowed = load_schema("chain_status")["properties"]["status"]["enum"]
        self.assertEqual(sorted(load_policy()["status_severity"]), sorted(allowed))


class VersionTest(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(parse_version("0.12.3"), (0, 12, 3))
        for bad in ("1.2", "v1.2.3", "1.2.3.4", ""):
            with self.assertRaises(ValueError):
                parse_version(bad)

    def test_compatibility_while_zero(self):
        self.assertTrue(compatible("0.1.0", "0.1.9"))
        self.assertFalse(compatible("0.1.0", "0.2.0"))
        self.assertFalse(compatible("0.1.0", "1.1.0"))

    def test_compatibility_from_one(self):
        self.assertTrue(compatible("1.0.0", "1.4.2"))
        self.assertFalse(compatible("1.0.0", "2.0.0"))

    def test_current_schema_version_reads_itself(self):
        self.assertTrue(compatible(SCHEMA_VERSION, SCHEMA_VERSION))

    def test_unknown_rule_is_refused(self):
        with self.assertRaises(ValueError):
            compatible("0.0.1", "0.0.1", {"status_severity": [], "compatibility": "never"})


if __name__ == "__main__":
    unittest.main()
