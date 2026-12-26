"""NEXUSWAVE-CORE - the checker of messages.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import contextlib
import io
import json
import tempfile

from nexuswave_core.check import check_lines, main, message_problems
from nexuswave_core.envelope import make_envelope

ACCEPT = sorted((ROOT / "conformance" / "accept").glob("envelope.*.json"))


class CheckTest(unittest.TestCase):
    def test_accepted_envelopes_of_the_conformance_folder_have_accepted_payloads(self):
        self.assertTrue(ACCEPT)
        for path in ACCEPT:
            with self.subTest(path.name):
                self.assertEqual(message_problems(json.loads(path.read_text(encoding="utf-8"))), [])

    def test_the_payload_is_checked_by_its_channel(self):
        good = make_envelope("audio.mpx.status", "mpx-1", {"node_id": "mpx-1", "metrics": {}}, 1)
        self.assertEqual(message_problems(good), [])
        bad = {**good, "payload": {"node_id": "mpx-1"}}
        self.assertEqual(message_problems(bad), ["telemetry.metrics: missing"])
        self.assertTrue(message_problems({**good, "source": "-x"}))

    def test_lines_are_numbered_and_an_empty_file_fails(self):
        count, found = check_lines(["", "{", '{"a": NaN}'])
        self.assertEqual(count, 2)
        self.assertEqual(found, ["line 2: not JSON", "line 3: not JSON"])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "m.jsonl"
            path.write_text("", encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main([str(path)]), 1)
                path.write_text(json.dumps(make_envelope("state.heartbeat", "a", {}, 1)) + "\n", encoding="utf-8")
                self.assertEqual(main([str(path)]), 0)


if __name__ == "__main__":
    unittest.main()
