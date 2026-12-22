"""NEXUSWAVE-CORE - limits and contract edge cases of the schemas, the envelope and the topics.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from nexuswave_core import SCHEMA_VERSION
from nexuswave_core.contracts import SCHEMA_DIR, load_schema, validate
from nexuswave_core.envelope import is_expired, make_envelope
from nexuswave_core.topics import subscription_for_all_nodes, topic


def envelope(**changes):
    message = {"schema_version": SCHEMA_VERSION, "msg_type": "state.heartbeat", "msg_id": "m-1",
               "timestamp_ms": 0, "source": "mpx-1", "payload": {}}
    message.update(changes)
    return message


class IdentifierLimitsTest(unittest.TestCase):
    def test_source_length_boundary(self):
        self.assertEqual(validate("envelope", envelope(source="a" * 63)), [])
        self.assertNotEqual(validate("envelope", envelope(source="a" * 64)), [])

    def test_source_shape(self):
        for good in ("a", "0", "a-b", "9-x"):
            self.assertEqual(validate("envelope", envelope(source=good)), [], good)
        for bad in ("", "-a", "A", "a_b", "a b", "a/b", "é"):
            self.assertNotEqual(validate("envelope", envelope(source=bad)), [], repr(bad))

    def test_trailing_newline_is_not_an_identifier(self):
        for bad in ("mpx-1\n", "mpx-1\r\n"):
            self.assertNotEqual(validate("envelope", envelope(source=bad)), [], repr(bad))
            self.assertNotEqual(validate("envelope", envelope(destination=bad)), [], repr(bad))
            self.assertNotEqual(validate("telemetry", {"node_id": bad, "metrics": {}}), [], repr(bad))

    def test_every_pattern_is_anchored(self):
        for path in sorted(SCHEMA_DIR.glob("*.schema.json")):
            text = path.read_text(encoding="utf-8")
            for line in text.splitlines():
                if '"pattern"' in line:
                    self.assertIn('"^', line, path.name)
                    self.assertIn('$"', line, path.name)


class NumberLimitsTest(unittest.TestCase):
    def test_timestamp_boundary(self):
        self.assertEqual(validate("envelope", envelope(timestamp_ms=0)), [])
        self.assertNotEqual(validate("envelope", envelope(timestamp_ms=-1)), [])

    def test_integers_are_not_booleans_floats_or_strings(self):
        for bad in (True, False, 1.0, 1.5, "1", None):
            self.assertNotEqual(validate("envelope", envelope(timestamp_ms=bad)), [], repr(bad))
            self.assertNotEqual(validate("command", {"request_id": "r", "name": "n", "expires_ms": bad}), [], repr(bad))

    def test_large_integers_are_accepted(self):
        self.assertEqual(validate("envelope", envelope(timestamp_ms=2**53)), [])

    def test_uptime_boundary(self):
        self.assertEqual(validate("health", {"node_id": "n", "status": "ok", "uptime_s": 0}), [])
        self.assertNotEqual(validate("health", {"node_id": "n", "status": "ok", "uptime_s": -1}), [])


class ShapeLimitsTest(unittest.TestCase):
    def test_non_objects_are_refused_by_every_schema(self):
        for path in sorted(SCHEMA_DIR.glob("*.schema.json")):
            name = path.name.split(".")[0]
            for value in ([], "text", 1, None, True):
                self.assertNotEqual(validate(name, value), [], f"{name} {value!r}")

    def test_empty_object_reports_every_required_field(self):
        for path in sorted(SCHEMA_DIR.glob("*.schema.json")):
            name = path.name.split(".")[0]
            required = load_schema(name)["required"]
            problems = validate(name, {})
            self.assertEqual(len(problems), len(required), name)
            for key in required:
                self.assertIn(f"{name}.{key}: missing", problems)

    def test_unknown_fields_are_refused_by_every_schema(self):
        for path in sorted(SCHEMA_DIR.glob("*.schema.json")):
            name = path.name.split(".")[0]
            self.assertIs(load_schema(name).get("additionalProperties"), False, name)

    def test_array_items_are_checked_with_their_index(self):
        problems = validate("health", {"node_id": "n", "status": "ok", "messages": ["fine", 3]})
        self.assertEqual(problems, ["health.messages[1]: expected string"])
        self.assertEqual(validate("health", {"node_id": "n", "status": "ok", "messages": []}), [])

    def test_wrong_type_stops_further_checks_of_that_value(self):
        self.assertEqual(validate("envelope", envelope(payload="x")), ["envelope.payload: expected object"])

    def test_chain_status_needs_at_least_a_stage_status(self):
        problems = validate("chain_status", {"chain_id": "c", "status": "ok", "stages": [{"node_id": "n"}]})
        self.assertNotEqual(problems, [])

    def test_validation_does_not_modify_its_input(self):
        message = envelope(extra=1)
        before = dict(message)
        validate("envelope", message)
        self.assertEqual(message, before)


class EnvelopeLimitsTest(unittest.TestCase):
    def test_expiry_boundary(self):
        message = envelope(expires_ms=100)
        self.assertFalse(is_expired(message, 99))
        self.assertTrue(is_expired(message, 100))
        self.assertTrue(is_expired(message, 101))

    def test_zero_expiry_is_an_expiry(self):
        self.assertTrue(is_expired(envelope(expires_ms=0), 0))

    def test_no_expiry_never_expires(self):
        self.assertFalse(is_expired(envelope(), 10**15))

    def test_make_envelope_refuses_what_the_contract_refuses(self):
        for source, stamp in (("Bad", 1), ("", 1), ("mpx-1", -1)):
            with self.assertRaises(ValueError):
                make_envelope("state.heartbeat", source, {}, stamp)

    def test_make_envelope_ids_are_unique_and_valid(self):
        first = make_envelope("state.heartbeat", "mpx-1", {}, 0)
        second = make_envelope("state.heartbeat", "mpx-1", {}, 0)
        self.assertNotEqual(first["msg_id"], second["msg_id"])
        self.assertEqual(validate("envelope", first), [])

    def test_every_message_type_is_accepted(self):
        for msg_type in load_schema("envelope")["properties"]["msg_type"]["enum"]:
            self.assertEqual(validate("envelope", envelope(msg_type=msg_type)), [], msg_type)

    def test_every_result_is_accepted_and_others_refused(self):
        for result in load_schema("envelope")["properties"]["result"]["enum"]:
            self.assertEqual(validate("envelope", envelope(result=result)), [], result)
        self.assertNotEqual(validate("envelope", envelope(result="maybe")), [])


class TopicLimitsTest(unittest.TestCase):
    def test_wildcards_and_separators_are_not_node_ids(self):
        for bad in ("", "+", "#", "a/b", "a+", "#a"):
            with self.assertRaises(ValueError, msg=repr(bad)):
                topic(bad, "state.heartbeat")

    def test_every_message_type_gets_a_topic_under_the_node(self):
        for msg_type in load_schema("envelope")["properties"]["msg_type"]["enum"]:
            name = topic("mpx-1", msg_type)
            self.assertTrue(name.startswith("nexuswave/mpx-1/"), name)
            self.assertNotIn(".", name)
            self.assertNotIn("+", name)
            self.assertNotIn("#", name)

    def test_topics_are_unique_per_message_type(self):
        types = load_schema("envelope")["properties"]["msg_type"]["enum"]
        self.assertEqual(len({topic("n", item) for item in types}), len(types))

    def test_subscription_covers_the_root(self):
        self.assertEqual(subscription_for_all_nodes(), "nexuswave/+/#")
        self.assertTrue(topic("mpx-1", "node.command").startswith("nexuswave/"))


if __name__ == "__main__":
    unittest.main()
