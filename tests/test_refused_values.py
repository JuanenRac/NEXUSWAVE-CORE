"""NEXUSWAVE-CORE - values that are refused at the edges of the contracts.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from nexuswave_core.alarms import LANGUAGES, alarm_text, catalogue
from nexuswave_core.chain import chain_status, compatible, overall_status, parse_version
from nexuswave_core.envelope import is_expired, make_envelope
from nexuswave_core.redundancy import LegObservation, RedundancyConfig, RedundancyController, load_config
from nexuswave_core.topics import topic


class ObservationTest(unittest.TestCase):
    def test_each_field_of_an_observation_is_checked(self):
        for bad in ({"observed_ms": -1}, {"observed_ms": 1.5}, {"observed_ms": True}, {"link": "slow"},
                    {"status": "bad"}, {"level_dbfs": float("nan")}, {"level_dbfs": "-20"}, {"level_dbfs": True},
                    {"on_air": "false"}, {"on_air": 1}, {"on_air": None}):
            with self.assertRaises(ValueError, msg=repr(bad)):
                LegObservation(**{"observed_ms": 1, **bad})

    def test_digital_silence_is_a_level(self):
        self.assertEqual(LegObservation(1, level_dbfs=float("-inf"), on_air=True).level_dbfs, float("-inf"))

    def test_a_configuration_that_is_not_an_object_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "redundancy.json"
            for text in ("[]", "1", '"x"'):
                path.write_text(text, encoding="utf-8")
                with self.assertRaises(ValueError, msg=text):
                    load_config(path)

    def test_automatic_return_is_a_boolean(self):
        with self.assertRaises(ValueError):
            RedundancyConfig(automatic_return="yes")

    def test_release_and_unlock_with_nothing_to_do_record_nothing(self):
        controller = RedundancyController("fm-chain", 0)
        controller.release("ana", 1)
        controller.unlock("ana", 2)
        self.assertEqual(controller.events(), [])
        for by in ("", None, 3):
            with self.assertRaises(ValueError, msg=repr(by)):
                controller.unlock(by, 3)

    def test_a_report_from_the_future_or_an_unknown_leg_is_refused(self):
        controller = RedundancyController("fm-chain", 0)
        with self.assertRaises(ValueError):
            controller.peer_report("other", "main", 10, 5)
        with self.assertRaises(ValueError):
            controller.peer_report("other", "spare", 1, 5)
        with self.assertRaises(ValueError):
            controller.observe("spare", LegObservation(1), 5)
        with self.assertRaises(ValueError):
            controller.observe("main", LegObservation(10), 5)


class NamesAndVersionsTest(unittest.TestCase):
    def test_a_message_type_cannot_add_levels_or_wildcards_to_a_topic(self):
        for bad in ("", "a/b", "#", "a.+", "a..b", ".a", "a.", "a b", "a\n", None, 4):
            with self.assertRaises(ValueError, msg=repr(bad)):
                topic("mpx-1", bad)
        self.assertEqual(topic("mpx-1", "node.command.result"), "nexuswave/mpx-1/node/command/result")

    def test_versions_that_are_not_three_numbers_are_refused(self):
        for bad in ("1.2", "1.2.3.4", "v1.2.3", "1.2.3\n", "\u0661.2.3", None, 123):
            with self.assertRaises(ValueError, msg=repr(bad)):
                parse_version(bad)
        self.assertTrue(compatible("1.0.0", "1.9.9"))
        self.assertFalse(compatible("1.0.0", "2.0.0"))
        with self.assertRaises(ValueError):
            compatible("1.0.0", "1.0.0", {"compatibility": "anything"})

    def test_a_chain_is_as_bad_as_its_worst_stage(self):
        self.assertEqual(overall_status([]), "unknown")
        self.assertEqual(chain_status("fm", [{"status": "ok"}, {"status": "fault"}])["status"], "fault")
        with self.assertRaises(ValueError):
            overall_status(["ok", "broken"])


class EnvelopeAndAlarmTest(unittest.TestCase):
    def test_an_envelope_that_would_be_refused_is_not_built(self):
        for arguments in (("state.other", "mpx-1", {}, 1), ("state.heartbeat", "MPX", {}, 1),
                          ("state.heartbeat", "mpx-1", [], 1), ("state.heartbeat", "mpx-1", {}, -1),
                          ("state.heartbeat", "mpx-1", {}, 1.5)):
            with self.assertRaises(ValueError, msg=repr(arguments)):
                make_envelope(*arguments)

    def test_two_envelopes_have_their_own_identifiers(self):
        one, two = (make_envelope("state.heartbeat", "mpx-1", {}, 1) for _ in range(2))
        self.assertNotEqual(one["msg_id"], two["msg_id"])
        json.dumps(one)

    def test_a_message_expires_at_its_time_and_not_before(self):
        self.assertFalse(is_expired({}, 10**15))
        self.assertFalse(is_expired({"expires_ms": 5}, 4))
        self.assertTrue(is_expired({"expires_ms": 5}, 5))

    def test_every_code_has_a_title_and_an_action_in_the_eight_languages(self):
        for code, entry in catalogue().items():
            for language in LANGUAGES:
                title, action = entry["text"][language]["title"], entry["text"][language]["action"]
                self.assertTrue(title.strip() and action.strip(), f"{code} {language}")
                self.assertEqual(alarm_text(code, language), (title, action))
        self.assertEqual(alarm_text("no.such.code", "es"), ("no.such.code", ""))


if __name__ == "__main__":
    unittest.main()
