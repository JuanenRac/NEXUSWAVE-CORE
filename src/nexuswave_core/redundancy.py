"""NEXUSWAVE-CORE - main and backup chain: health of each leg, switch rules, manual override and event log.

A pure model: observations, peer reports and the clock are passed in, so it is deterministic. Its only output is which leg
is selected. It sends nothing, and it has no order to any transmitter: a switchover never switches RF on. The thresholds come
from redundancy.json.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""

from __future__ import annotations

import json
import math
import re
from collections import deque
from dataclasses import dataclass, fields
from pathlib import Path
from typing import Any

CONFIG_FILE = Path(__file__).resolve().parent / "redundancy.json"
CHAIN_ID = re.compile(r"[a-z0-9][a-z0-9-]{0,62}")
DAY_MS = 86_400_000
# A chain has a few controllers. The limit keeps made-up names from filling the memory of a controller that runs for months.
MAX_PEERS = 16
MAX_PEER_NAME = 64

MAIN = "main"
BACKUP = "backup"
LEGS = (MAIN, BACKUP)

OK = "ok"
DEGRADED = "degraded"
FAILED = "failed"
UNKNOWN = "unknown"

LINKS = ("up", "degraded", "lost", "unknown")
STATUSES = ("ok", "degraded", "fault", "unknown")

# name -> (lowest, highest) accepted value
LIMITS: dict[str, tuple[float, float]] = {
    "stale_after_ms": (100, DAY_MS),
    "silence_dbfs": (-120, 0),
    "silence_hysteresis_db": (0, 30),
    "silence_after_ms": (100, DAY_MS),
    "switch_hold_off_ms": (100, DAY_MS),
    "recover_after_ms": (100, DAY_MS),
    "return_hold_off_ms": (100, DAY_MS),
    "min_dwell_ms": (0, DAY_MS),
    "max_automatic_switches": (1, 100),
    "flap_window_ms": (1000, DAY_MS),
    "split_after_ms": (100, DAY_MS),
    "max_events": (10, 100_000),
}
_DECIBELS = ("silence_dbfs", "silence_hysteresis_db")


@dataclass(frozen=True)
class RedundancyConfig:
    stale_after_ms: int = 3000
    silence_dbfs: float = -50.0
    silence_hysteresis_db: float = 3.0
    silence_after_ms: int = 5000
    switch_hold_off_ms: int = 2000
    recover_after_ms: int = 5000
    return_hold_off_ms: int = 30000
    min_dwell_ms: int = 10000
    automatic_return: bool = False
    max_automatic_switches: int = 3
    flap_window_ms: int = 600000
    split_after_ms: int = 3000
    max_events: int = 500

    def __post_init__(self) -> None:
        if type(self.automatic_return) is not bool:
            raise ValueError("automatic_return is true or false")
        for name, (low, high) in LIMITS.items():
            value = getattr(self, name)
            kinds = (int, float) if name in _DECIBELS else (int,)
            if type(value) not in kinds or not math.isfinite(value) or not low <= value <= high:
                raise ValueError(f"{name} must be a number from {low} to {high}: {value!r}")
        if self.return_hold_off_ms < self.recover_after_ms:
            raise ValueError("return_hold_off_ms must not be shorter than recover_after_ms")


def load_config(path: str | Path = CONFIG_FILE) -> RedundancyConfig:
    """Reads the switch settings; unknown keys are refused so a typo is not silent."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("the configuration must be a JSON object")
    unknown = sorted(set(data) - {field.name for field in fields(RedundancyConfig)})
    if unknown:
        raise ValueError("unknown setting: " + ", ".join(unknown))
    return RedundancyConfig(**data)


@dataclass(frozen=True)
class LegObservation:
    """What is known about one leg. `observed_ms` is the time the data was produced, not the time it was read."""

    observed_ms: int
    link: str = "up"
    status: str = "ok"
    level_dbfs: float | None = None
    on_air: bool = False

    def __post_init__(self) -> None:
        if type(self.observed_ms) is not int or self.observed_ms < 0:
            raise ValueError("observed_ms is a time in milliseconds")
        if self.link not in LINKS:
            raise ValueError(f"unknown link state {self.link!r}")
        if self.status not in STATUSES:
            raise ValueError(f"unknown status {self.status!r}")
        if self.level_dbfs is not None and (type(self.level_dbfs) not in (int, float) or math.isnan(self.level_dbfs)):
            raise ValueError("level_dbfs is not a number")
        # A text such as "false" would count as true and lock the chain as both legs on air.
        if type(self.on_air) is not bool:
            raise ValueError("on_air is true or false")


@dataclass
class _Leg:
    observation: LegObservation | None = None
    health: str = UNKNOWN
    reasons: tuple[str, ...] = ()
    silent_since: int | None = None
    failed_since: int | None = None  # kept until the leg has been good for recover_after_ms
    good_since: int | None = None

    @property
    def usable(self) -> bool:
        return self.health in (OK, DEGRADED) and self.failed_since is None


class RedundancyController:
    """Selects the main or the backup leg of one chain.

    Call `observe` and `peer_report` with what arrives and `evaluate` on a regular period shorter than the hold-off times.
    """

    def __init__(self, chain_id: str, now_ms: int, config: RedundancyConfig | None = None,
                 active: str = MAIN, controller_id: str = "controller") -> None:
        if not isinstance(chain_id, str) or not CHAIN_ID.fullmatch(chain_id):
            raise ValueError(f"not a chain identifier: {chain_id!r}")
        _check_leg(active)
        self.chain_id = chain_id
        self.controller_id = controller_id
        self.config = config or RedundancyConfig()
        self.active = active
        self.manual = False
        self.term = 0
        self.last_switch_ms: int | None = None
        self._started_ms = now_ms
        self._now_ms = now_ms
        self._legs = {leg: _Leg() for leg in LEGS}
        self._locks: set[str] = set()
        self._auto_switches: deque[int] = deque()
        self._peers: dict[str, tuple[str, int]] = {}
        self._split_since: int | None = None
        self._standby_reported = False
        self._events: deque[dict[str, Any]] = deque(maxlen=self.config.max_events)
        self._sequence = 0

    @property
    def locks(self) -> list[str]:
        return sorted(self._locks)

    def observe(self, leg: str, observation: LegObservation, now_ms: int) -> bool:
        """Records data about a leg. Data that is not newer than what is held is ignored and returns False."""
        _check_leg(leg)
        if observation.observed_ms > now_ms:
            raise ValueError("an observation cannot come from the future")
        self._advance(now_ms)
        state = self._legs[leg]
        if state.observation is not None and observation.observed_ms <= state.observation.observed_ms:
            return False
        state.observation = observation
        level = observation.level_dbfs
        if level is not None:
            if level < self.config.silence_dbfs:
                if state.silent_since is None:
                    state.silent_since = observation.observed_ms
            elif level >= self.config.silence_dbfs + self.config.silence_hysteresis_db:
                state.silent_since = None
        self._update(leg, now_ms)
        return True

    def peer_report(self, controller_id: str, active: str, observed_ms: int, now_ms: int) -> None:
        """Records which leg another controller of the same chain says is selected.

        At most MAX_PEERS controllers are kept: a further one takes the place of the oldest report that agrees with this
        controller, and is left out when every report kept already disagrees.
        """
        _check_leg(active)
        if not isinstance(controller_id, str) or not 0 < len(controller_id) <= MAX_PEER_NAME:
            raise ValueError(f"a controller identifier is a text of 1 to {MAX_PEER_NAME} characters")
        if observed_ms > now_ms:
            raise ValueError("a report cannot come from the future")
        self._advance(now_ms)
        held = self._peers.get(controller_id)
        if controller_id == self.controller_id or (held is not None and observed_ms <= held[1]):
            return
        if held is None and len(self._peers) >= MAX_PEERS:
            agreeing = [(when, name) for name, (leg, when) in self._peers.items() if leg == self.active]
            if not agreeing:
                return
            del self._peers[min(agreeing)[1]]
        self._peers[controller_id] = (active, observed_ms)

    def evaluate(self, now_ms: int) -> str:
        """Applies the rules at a time and returns the selected leg."""
        self._advance(now_ms)
        for leg in LEGS:
            self._update(leg, now_ms)
        conflict = self._conflict(now_ms)
        if conflict is None:
            self._split_since = None
        else:
            if self._split_since is None:
                self._split_since = now_ms
            if now_ms - self._split_since >= self.config.split_after_ms:
                self._lock("split_brain", conflict, now_ms)
        # While another controller or the legs disagree nothing is switched by itself, even before the lock is set.
        if conflict is None and not self.manual and not self._locks:
            self._apply_rules(now_ms)
        return self.active

    def select(self, leg: str, by: str, now_ms: int) -> None:
        """Manual override: selects a leg, healthy or not, and stops automatic switching until `release`."""
        _check_leg(leg)
        _check_operator(by)
        self._advance(now_ms)
        for name in LEGS:
            self._update(name, now_ms)
        self.manual = True
        self._record(now_ms, "override_set", self._legs[leg].health, leg=leg, by=by)
        if leg != self.active:
            self._switch(leg, "manual", now_ms, by=by)

    def release(self, by: str, now_ms: int) -> None:
        """Ends the manual override. The selected leg stays; the waiting times start again."""
        _check_operator(by)
        self._advance(now_ms)
        if not self.manual:
            return
        self.manual = False
        for leg in self._legs.values():
            leg.good_since = None
            if leg.failed_since is not None:
                leg.failed_since = now_ms
        self._record(now_ms, "override_released", "operator", by=by)

    def unlock(self, by: str, now_ms: int) -> None:
        """An operator clears the locks. A conflict that is still there locks again."""
        _check_operator(by)
        self._advance(now_ms)
        if not self._locks:
            return
        cleared = ",".join(self.locks)
        self._locks.clear()
        self._auto_switches.clear()
        self._peers.clear()
        self._split_since = None
        self._record(now_ms, "unlocked", cleared, by=by)

    def status(self, now_ms: int) -> dict[str, Any]:
        """A redundancy_status value."""
        self._advance(now_ms)
        value: dict[str, Any] = {
            "chain_id": self.chain_id,
            "active": self.active,
            "mode": "manual" if self.manual else "automatic",
            "locks": self.locks,
            "term": self.term,
            "time_ms": now_ms,
            "legs": [{"leg": name, "health": leg.health, "usable": leg.usable, "reasons": list(leg.reasons)}
                     for name, leg in self._legs.items()],
        }
        if self.last_switch_ms is not None:
            value["last_switch_ms"] = self.last_switch_ms
        return value

    def events(self, after: int = 0) -> list[dict[str, Any]]:
        """The kept redundancy_event values with a sequence number above `after`, oldest first."""
        return [dict(event) for event in self._events if event["sequence"] > after]

    def _advance(self, now_ms: int) -> None:
        if now_ms < self._now_ms:
            raise ValueError("the clock cannot go backwards")
        self._now_ms = now_ms

    def _raw(self, leg: _Leg, now_ms: int) -> tuple[str, tuple[str, ...]]:
        seen = leg.observation
        if seen is None:
            if now_ms - self._started_ms >= self.config.stale_after_ms:
                return FAILED, ("no_data",)
            return UNKNOWN, ("no_data",)
        if now_ms - seen.observed_ms >= self.config.stale_after_ms:
            return FAILED, ("stale",)
        failures = []
        if seen.link == "lost":
            failures.append("link_lost")
        if seen.status == "fault":
            failures.append("fault")
        if leg.silent_since is not None and now_ms - leg.silent_since >= self.config.silence_after_ms:
            failures.append("silence")
        if failures:
            return FAILED, tuple(failures)
        if seen.link == "unknown" or seen.status == "unknown":
            return UNKNOWN, ("not_reported",)
        warnings = []
        if seen.link == "degraded":
            warnings.append("link_degraded")
        if seen.status == "degraded":
            warnings.append("status_degraded")
        if leg.silent_since is not None:
            warnings.append("low_level")
        return (DEGRADED, tuple(warnings)) if warnings else (OK, ())

    def _update(self, name: str, now_ms: int) -> None:
        leg = self._legs[name]
        health, reasons = self._raw(leg, now_ms)
        if health == UNKNOWN and leg.failed_since is not None:
            health = FAILED  # losing sight of a failed leg is no sign that it recovered
        if health == FAILED:
            leg.good_since = None
            if leg.failed_since is None:
                leg.failed_since = now_ms
        elif health == UNKNOWN:
            leg.good_since = None
        else:
            if leg.good_since is None:
                leg.good_since = now_ms
            if leg.failed_since is not None and now_ms - leg.good_since >= self.config.recover_after_ms:
                leg.failed_since = None
        if health != leg.health:
            self._record(now_ms, "leg_health", ",".join((health, *reasons)), leg=name)
        leg.health, leg.reasons = health, reasons

    def _conflict(self, now_ms: int) -> str | None:
        since = -1 if self.last_switch_ms is None else self.last_switch_ms
        for active, observed_ms in self._peers.values():
            # A report older than our last switch cannot know about it. A disagreement is kept after the peer goes
            # silent: only a newer report that agrees, or an operator, ends it.
            if observed_ms > since and active != self.active:
                return "peer_disagrees"
        on_air = [leg.observation for leg in self._legs.values()
                  if leg.observation is not None and leg.observation.on_air
                  and leg.observation.observed_ms > since
                  and now_ms - leg.observation.observed_ms < self.config.stale_after_ms]
        return "both_on_air" if len(on_air) == len(LEGS) else None

    def _apply_rules(self, now_ms: int) -> None:
        config = self.config
        other = BACKUP if self.active == MAIN else MAIN
        current, standby = self._legs[self.active], self._legs[other]
        failing = (current.health == FAILED and current.failed_since is not None
                   and now_ms - current.failed_since >= config.switch_hold_off_ms)
        returning = (config.automatic_return and other == MAIN and standby.good_since is not None
                     and now_ms - standby.good_since >= config.return_hold_off_ms)
        if not failing:
            self._standby_reported = False
        if failing and not standby.usable:
            if not self._standby_reported:
                self._record(now_ms, "no_usable_standby", ",".join(current.reasons), leg=other)
                self._standby_reported = True
            return
        if not standby.usable or not (failing or returning):
            return
        if self.last_switch_ms is not None and now_ms - self.last_switch_ms < config.min_dwell_ms:
            return
        while self._auto_switches and now_ms - self._auto_switches[0] >= config.flap_window_ms:
            self._auto_switches.popleft()
        if len(self._auto_switches) >= config.max_automatic_switches:
            self._lock("flapping", "too_many_switches", now_ms)
            return
        self._auto_switches.append(now_ms)
        self._switch(other, ",".join(current.reasons) if failing else "main_recovered", now_ms)

    def _switch(self, leg: str, reason: str, now_ms: int, by: str | None = None) -> None:
        self.active = leg
        self.term += 1
        self.last_switch_ms = now_ms
        self._standby_reported = False
        self._record(now_ms, "switch", reason, leg=leg, by=by)

    def _lock(self, lock: str, reason: str, now_ms: int) -> None:
        if lock not in self._locks:
            self._locks.add(lock)
            self._record(now_ms, "locked", f"{lock},{reason}")

    def _record(self, now_ms: int, kind: str, reason: str, leg: str | None = None, by: str | None = None) -> None:
        self._sequence += 1
        event: dict[str, Any] = {"chain_id": self.chain_id, "sequence": self._sequence, "time_ms": now_ms,
                                 "kind": kind, "reason": reason}
        if leg is not None:
            event["leg"] = leg
        if by is not None:
            event["by"] = by
        self._events.append(event)


def _check_leg(leg: str) -> None:
    if leg not in LEGS:
        raise ValueError(f"unknown leg {leg!r}")


def _check_operator(by: str) -> None:
    if not isinstance(by, str) or not by:
        raise ValueError("an override names who asks for it")
