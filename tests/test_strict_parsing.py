"""NEXUSWAVE-CORE - strict reading of versions and refusal of schema keywords the checker does not apply.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from nexuswave_core.chain import compatible, parse_version
from nexuswave_core.contracts import SchemaError, _errors, validate


class VersionTextTest(unittest.TestCase):
    def test_plain_ascii_versions_are_read(self):
        self.assertEqual(parse_version("0.0.1"), (0, 0, 1))
        self.assertEqual(parse_version("12.34.56"), (12, 34, 56))

    def test_a_trailing_line_break_is_refused(self):
        for text in ("0.0.1\n", "0.0.1\r\n", "\n0.0.1", " 0.0.1"):
            with self.assertRaises(ValueError, msg=repr(text)):
                parse_version(text)

    def test_digits_of_other_scripts_are_refused(self):
        for text in ("\u0661.\u0662.\u0663", "1.2.\u0663", "\uff11.\uff12.\uff13"):
            with self.assertRaises(ValueError, msg=repr(text)):
                parse_version(text)

    def test_something_that_is_not_text_is_refused_as_a_version(self):
        for value in (None, 1, 1.5, ["0.0.1"]):
            with self.assertRaises(ValueError, msg=repr(value)):
                parse_version(value)

    def test_compatibility_refuses_the_same_forms(self):
        with self.assertRaises(ValueError):
            compatible("0.0.1\n", "0.0.1")
        with self.assertRaises(ValueError):
            compatible("0.0.1", "\u0660.\u0660.\u0661")


class SchemaKeywordTest(unittest.TestCase):
    def test_a_keyword_that_is_not_applied_is_refused(self):
        for keyword, value in (("maxLength", 3), ("minLength", 1), ("const", "a"), ("format", "date-time"), ("oneOf", [])):
            with self.assertRaises(SchemaError, msg=keyword):
                _errors("abc", {"type": "string", keyword: value}, "x")

    def test_the_refusal_reaches_nested_schemas(self):
        schema = {"type": "object", "properties": {"a": {"type": "string", "maxLength": 3}}}
        with self.assertRaises(SchemaError):
            _errors({"a": "abc"}, schema, "x")

    def test_the_keywords_of_the_shipped_schemas_are_all_applied(self):
        names = ("alarm", "capabilities", "chain_status", "command", "config", "envelope", "health", "identity", "telemetry")
        for name in names:
            validate(name, {})


if __name__ == "__main__":
    unittest.main()
