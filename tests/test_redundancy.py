"""NEXUSWAVE-CORE - tests of the main and backup switching, with injected faults and a simulated clock.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""
import dataclasses
import json
import random
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from nexuswave_core.contracts import load_schema, validate
from nexuswave_core.redundancy import (CONFIG_FILE, LIMITS, LegObservation, RedundancyConfig, RedundancyController,
                                       load_config)

TICK = 500


class Bench:
    """A controller, a simulated clock and two legs whose faults are injected."""

    def __init__(self, **settings):
        self.now = 0
        self.controller = RedundancyController("fm-chain", 0, RedundancyConfig(**settings))
        self.legs = {"main": {}, "backup": {}}
        self.silent = set()  # legs whose data stops arriving

    def run(self, milliseconds):
        for _ in range(milliseconds // TICK):
            self.now += TICK
            for name, data in self.legs.items():
                if name not in self.silent:
                    self.controller.observe(name, LegObservation(self.now, **data), self.now)
            self.controller.evaluate(self.now)
        return self.controller.active

    def fail(self, leg, **data):
        self.legs[leg] = data

    def heal(self, leg):
        self.legs[leg] = {}
        self.silent.discard(leg)

    def events(self, kind):
        return [event for event in self.controller.events() if event["kind"] == kind]


class HealthyTest(unittest.TestCase):
    def test_nothing_happens_without_a_fault(self):
        bench = Bench()
        self.assertEqual(bench.run(120000), "main")
        self.assertEqual(bench.controller.term, 0)
        self.assertEqual(bench.events("switch"), [])


class LinkLossTest(unittest.TestCase):
    def test_switches_after_the_hold_off_and_not_before(self):
        bench = Bench()
        bench.run(10000)
        bench.fail("main", link="lost")
        self.assertEqual(bench.run(2000), "main")
        self.assertEqual(bench.run(500), "backup")
        switch = bench.events("switch")[0]
        self.assertEqual((switch["leg"], switch["reason"]), ("backup", "link_lost"))

    def test_a_short_blip_does_not_switch(self):
        bench = Bench()
        bench.run(10000)
        bench.fail("main", link="lost")
        bench.run(1500)
        bench.heal("main")
        self.assertEqual(bench.run(60000), "main")

    def test_a_failed_leg_that_becomes_unknown_stays_failed(self):
        bench = Bench()
        bench.run(10000)
        bench.fail("backup", link="lost")
        bench.fail("main", link="lost")
        bench.run(10000)
        bench.fail("main", link="unknown")
        bench.heal("backup")
        self.assertEqual(bench.run(10000), "backup")

    def test_a_degraded_link_does_not_switch(self):
        bench = Bench()
        bench.fail("main", link="degraded")
        self.assertEqual(bench.run(60000), "main")

    def test_no_switch_to_a_failed_standby(self):
        bench = Bench()
        bench.run(10000)
        bench.fail("backup", link="lost")
        bench.run(1000)
        bench.fail("main", link="lost")
        self.assertEqual(bench.run(30000), "main")
        self.assertEqual(len(bench.events("no_usable_standby")), 1)

    def test_a_standby_that_just_came_back_waits_to_be_usable(self):
        bench = Bench(recover_after_ms=5000)
        bench.fail("backup", link="lost")
        bench.run(10000)
        bench.heal("backup")
        bench.fail("main", link="lost")
        self.assertEqual(bench.run(4500), "main")
        self.assertEqual(bench.run(1500), "backup")


class SilenceTest(unittest.TestCase):
    def test_silent_audio_switches_after_its_time_and_the_hold_off(self):
        bench = Bench()
        bench.fail("main", level_dbfs=-18.0)
        bench.run(10000)
        bench.fail("main", level_dbfs=-90.0)
        self.assertEqual(bench.run(7000), "main")
        self.assertEqual(bench.run(1000), "backup")
        self.assertEqual(bench.events("switch")[0]["reason"], "silence")

    def test_a_pause_in_the_programme_does_not_switch(self):
        bench = Bench()
        bench.fail("main", level_dbfs=-90.0)
        bench.run(4000)
        bench.fail("main", level_dbfs=-18.0)
        self.assertEqual(bench.run(60000), "main")

    def test_the_level_has_hysteresis(self):
        bench = Bench(silence_dbfs=-50.0, silence_hysteresis_db=3.0)
        bench.fail("main", level_dbfs=-90.0)
        bench.run(1000)
        bench.fail("main", level_dbfs=-48.0)  # above the threshold, below threshold plus hysteresis
        self.assertEqual(bench.run(10000), "backup")


class StaleDataTest(unittest.TestCase):
    def test_data_that_stops_arriving_switches(self):
        bench = Bench()
        bench.run(10000)
        bench.silent.add("main")
        self.assertEqual(bench.run(4000), "main")
        self.assertEqual(bench.run(1500), "backup")
        self.assertEqual(bench.events("switch")[0]["reason"], "stale")

    def test_repeated_and_older_data_is_ignored(self):
        controller = RedundancyController("fm-chain", 0)
        self.assertTrue(controller.observe("main", LegObservation(1000), 1000))
        self.assertFalse(controller.observe("main", LegObservation(1000), 3000))
        self.assertFalse(controller.observe("main", LegObservation(500), 3000))
        controller.evaluate(4000)
        self.assertEqual(controller.status(4000)["legs"][0]["reasons"], ["stale"])

    def test_no_data_at_all_is_a_failure_after_the_stale_time(self):
        controller = RedundancyController("fm-chain", 0)
        controller.evaluate(1000)
        self.assertEqual(controller.status(1000)["legs"][0]["health"], "unknown")
        controller.evaluate(30000)
        self.assertEqual(controller.status(30000)["legs"][0]["health"], "failed")
        self.assertEqual(controller.active, "main")

    def test_both_legs_stale_keeps_the_selection(self):
        bench = Bench()
        bench.run(10000)
        bench.silent.update(("main", "backup"))
        self.assertEqual(bench.run(60000), "main")

    def test_time_from_the_future_or_backwards_is_refused(self):
        controller = RedundancyController("fm-chain", 1000)
        with self.assertRaises(ValueError):
            controller.observe("main", LegObservation(2000), 1500)
        with self.assertRaises(ValueError):
            controller.peer_report("other", "main", 2000, 1500)
        with self.assertRaises(ValueError):
            controller.evaluate(999)


class ReturnAndFlappingTest(unittest.TestCase):
    def test_stays_on_backup_unless_the_automatic_return_is_on(self):
        bench = Bench()
        bench.fail("main", link="lost")
        bench.run(20000)
        bench.heal("main")
        self.assertEqual(bench.run(120000), "backup")

    def test_automatic_return_waits_for_a_stable_main(self):
        bench = Bench(automatic_return=True)
        bench.run(10000)
        bench.fail("main", link="lost")
        bench.run(5000)
        bench.heal("main")
        self.assertEqual(bench.run(30000), "backup")
        self.assertEqual(bench.run(1000), "main")
        self.assertEqual(bench.events("switch")[-1]["reason"], "main_recovered")

    def test_an_unstable_main_never_gets_the_selection_back(self):
        bench = Bench(automatic_return=True)
        bench.fail("main", link="lost")
        bench.run(20000)
        for _ in range(20):
            bench.heal("main")
            bench.run(20000)
            bench.fail("main", link="lost")
            bench.run(1000)
        self.assertEqual(bench.controller.active, "backup")
        self.assertEqual(len(bench.events("switch")), 1)

    def test_minimum_dwell_between_switches(self):
        bench = Bench(min_dwell_ms=60000)
        bench.run(10000)
        bench.fail("main", link="lost")
        bench.run(10000)
        bench.heal("main")
        bench.run(10000)
        bench.fail("backup", link="lost")
        self.assertEqual(bench.run(20000), "backup")
        self.assertEqual(bench.run(30000), "main")

    def test_too_many_switches_lock_until_an_operator_unlocks(self):
        bench = Bench()
        bench.run(10000)
        for leg in ("main", "backup", "main", "backup", "main"):
            other = "backup" if leg == "main" else "main"
            bench.heal(other)
            bench.run(15000)
            bench.fail(leg, link="lost")
            bench.run(15000)
        self.assertEqual(len(bench.events("switch")), 3)
        self.assertEqual(bench.controller.locks, ["flapping"])
        bench.controller.unlock("op", bench.now)
        bench.heal("main")
        bench.fail("backup", link="lost")
        self.assertEqual(bench.run(15000), "main")


class ManualOverrideTest(unittest.TestCase):
    def test_override_selects_and_holds(self):
        bench = Bench(automatic_return=True)
        bench.run(10000)
        bench.controller.select("backup", "op", bench.now)
        self.assertEqual(bench.run(120000), "backup")
        bench.fail("backup", link="lost")
        self.assertEqual(bench.run(30000), "backup")
        self.assertEqual(bench.controller.status(bench.now)["mode"], "manual")
        self.assertEqual(bench.events("switch")[0]["by"], "op")

    def test_release_starts_the_waiting_times_again(self):
        bench = Bench()
        bench.run(10000)
        bench.controller.select("main", "op", bench.now)
        bench.fail("main", link="lost")
        bench.run(30000)
        bench.controller.release("op", bench.now)
        self.assertEqual(bench.run(1500), "main")
        self.assertEqual(bench.run(500), "backup")

    def test_an_override_names_the_operator_and_a_known_leg(self):
        controller = RedundancyController("fm-chain", 0)
        for leg, by in (("spare", "op"), ("main", "")):
            with self.assertRaises(ValueError):
                controller.select(leg, by, 0)
        self.assertEqual(controller.events(), [])


class SplitBrainTest(unittest.TestCase):
    def test_a_peer_that_disagrees_stops_automatic_switching(self):
        bench = Bench()
        bench.run(10000)
        bench.controller.peer_report("other", "backup", bench.now, bench.now)
        bench.run(5000)
        self.assertEqual(bench.controller.locks, ["split_brain"])
        bench.fail("main", link="lost")
        self.assertEqual(bench.run(30000), "main")
        self.assertIn("peer_disagrees", bench.events("locked")[0]["reason"])

    def test_the_lock_stays_after_the_peer_goes_silent(self):
        bench = Bench()
        bench.run(10000)
        bench.controller.peer_report("other", "backup", bench.now, bench.now)
        bench.run(600000)
        self.assertEqual(bench.controller.locks, ["split_brain"])
        bench.controller.unlock("op", bench.now)
        bench.run(10000)
        self.assertEqual(bench.controller.locks, [])

    def test_a_peer_that_catches_up_is_not_a_split(self):
        bench = Bench()
        bench.run(10000)
        bench.fail("main", link="lost")
        bench.run(3000)
        bench.controller.peer_report("other", "backup", bench.now, bench.now)
        bench.run(10000)
        self.assertEqual(bench.controller.locks, [])

    def test_both_legs_on_air_is_a_split(self):
        bench = Bench()
        bench.fail("main", on_air=True)
        bench.fail("backup", on_air=True)
        bench.run(10000)
        self.assertEqual(bench.controller.locks, ["split_brain"])
        self.assertIn("both_on_air", bench.events("locked")[0]["reason"])

    def test_the_operator_can_still_select_while_locked(self):
        bench = Bench()
        bench.controller.peer_report("other", "backup", 0, 0)
        bench.run(10000)
        bench.controller.select("backup", "op", bench.now)
        self.assertEqual(bench.run(1000), "backup")

    def test_own_reports_are_ignored(self):
        bench = Bench()
        bench.controller.peer_report("controller", "backup", 0, 0)
        bench.run(10000)
        self.assertEqual(bench.controller.locks, [])


class ContractTest(unittest.TestCase):
    def test_status_and_events_follow_the_schemas(self):
        bench = Bench()
        bench.run(10000)
        bench.fail("main", status="fault")
        bench.run(5000)
        bench.controller.select("main", "op", bench.now)
        bench.controller.release("op", bench.now)
        self.assertEqual(validate("redundancy_status", bench.controller.status(bench.now)), [])
        for event in bench.controller.events():
            self.assertEqual(validate("redundancy_event", event), [], event)

    def test_events_are_numbered_and_bounded(self):
        bench = Bench(max_events=10)
        for _ in range(30):
            bench.controller.select("backup", "op", bench.now)
            bench.controller.select("main", "op", bench.now)
        events = bench.controller.events()
        self.assertEqual(len(events), 10)
        self.assertEqual([e["sequence"] for e in events], list(range(events[0]["sequence"], events[0]["sequence"] + 10)))
        self.assertEqual(bench.controller.events(after=events[-1]["sequence"]), [])

    def test_no_order_to_a_transmitter_exists(self):
        text = json.dumps([load_schema("redundancy_status"), load_schema("redundancy_event")])
        self.assertNotIn("transmitter", text)


class ConfigurationTest(unittest.TestCase):
    def test_the_file_holds_the_defaults(self):
        self.assertEqual(load_config(), RedundancyConfig())
        stored = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        self.assertEqual(stored, dataclasses.asdict(RedundancyConfig()))

    def test_bad_settings_are_refused(self):
        for name, (low, high) in LIMITS.items():
            for value in (low - 1, high + 1, float("nan"), True, "5"):
                with self.subTest(name=name, value=value), self.assertRaises(ValueError):
                    RedundancyConfig(**{name: value})
        with self.assertRaises(ValueError):
            RedundancyConfig(automatic_return=1)
        with self.assertRaises(ValueError):
            RedundancyConfig(recover_after_ms=60000, return_hold_off_ms=30000)

    def test_unknown_keys_and_other_documents_are_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            for text in ('{"hold_off": 1}', "[]"):
                path = Path(folder) / "settings.json"
                path.write_text(text, encoding="utf-8")
                with self.assertRaises(ValueError):
                    load_config(path)

    def test_the_documentation_names_every_setting_with_its_default(self):
        text = (ROOT / "docs" / "REDUNDANCY.md").read_text(encoding="utf-8")
        for field in dataclasses.fields(RedundancyConfig):
            self.assertIn(f"| `{field.name}` | {json.dumps(field.default)} |", text)


class RandomFaultsTest(unittest.TestCase):
    def test_invariants_hold_under_random_faults(self):
        faults = ({}, {}, {"link": "lost"}, {"level_dbfs": -90.0}, {"status": "fault"}, {"link": "degraded"}, None)
        for seed in range(30):
            chooser = random.Random(seed)
            bench = Bench(automatic_return=bool(seed % 2))
            config = bench.controller.config
            for _ in range(400):
                leg = chooser.choice(("main", "backup"))
                fault = chooser.choice(faults)
                if fault is None:
                    bench.silent.add(leg)
                else:
                    bench.heal(leg)
                    bench.fail(leg, **fault)
                before, locked = bench.controller.active, bench.controller.locks
                bench.run(TICK * chooser.randint(1, 20))
                status = bench.controller.status(bench.now)
                self.assertEqual(validate("redundancy_status", status), [])
                if locked:
                    self.assertEqual(bench.controller.active, before, seed)
                if bench.controller.locks and chooser.random() < 0.05:
                    bench.controller.unlock("op", bench.now)
            switches = [event["time_ms"] for event in bench.events("switch")]
            for first, second in zip(switches, switches[1:], strict=False):
                self.assertGreaterEqual(second - first, config.min_dwell_ms, seed)


if __name__ == "__main__":
    unittest.main()
