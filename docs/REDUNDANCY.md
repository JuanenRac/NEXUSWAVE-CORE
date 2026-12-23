# Main and backup chain

`nexuswave_core.redundancy.RedundancyController` selects the `main` or the `backup` leg of one chain. It is a model for simulation: observations, the reports of other controllers and the clock are passed in by the caller, nothing is sent and nothing is opened. It has been tested with simulated faults only, never with equipment.

**A switchover never switches RF on.** The only output of the controller is which leg is selected. It has no order to any transmitter; `transmitter.start` stays an explicit, confirmed order of a person.

## What it is told

`observe(leg, LegObservation(observed_ms, link, status, level_dbfs, on_air), now_ms)`. `observed_ms` is the time the data was produced: data that is not newer than what is held is ignored, so a source that repeats its last answer becomes stale. `on_air` says that the leg believes its output is the one in use. `peer_report(controller_id, active, observed_ms, now_ms)` gives the selection of another controller of the same chain. `evaluate(now_ms)` applies the rules and must be called on a period shorter than the hold-off times.

## Health of a leg

| Health | When | Reasons |
|---|---|---|
| `failed` | no data since the start or data too old; link lost; status fault; silence for long enough | `no_data`, `stale`, `link_lost`, `fault`, `silence` |
| `unknown` | nothing to judge yet | `no_data`, `not_reported` |
| `degraded` | still usable | `link_degraded`, `status_degraded`, `low_level` |
| `ok` | none of the above | |

The level is silent below `silence_dbfs` and stops being silent only at `silence_dbfs` plus `silence_hysteresis_db`. A leg that failed is `usable` again only after `recover_after_ms` of good data, and it stays `failed` while what arrives is `unknown`.

## Rules

1. The selected leg is left when it has been failed for `switch_hold_off_ms` and the other leg is usable. With no usable standby the selection stays and `no_usable_standby` is logged.
2. With `automatic_return` on, the backup is left when the main leg has been good for `return_hold_off_ms`. It is off unless it is set.
3. Two automatic switches are at least `min_dwell_ms` apart.
4. Flapping: after `max_automatic_switches` automatic switches inside `flap_window_ms`, the next one is not made and the chain is locked (`flapping`).
5. Split brain: when another controller reports a different selection, or both legs say they are on air, nothing is switched by itself; if it lasts `split_after_ms` the chain is locked (`split_brain`). A disagreement is not forgotten because the peer goes silent.
6. A lock stays until `unlock(by, now_ms)`.
7. Manual override: `select(leg, by, now_ms)` selects a leg, healthy or not, also while locked, and stops automatic switching until `release(by, now_ms)`, which starts the waiting times again.

## State and event log

`status(now_ms)` is a `redundancy_status` value and `events(after)` gives `redundancy_event` values, numbered from 1; the oldest are dropped beyond `max_events`. The log is kept in memory only.

## Settings

`redundancy.json` holds the defaults; `load_config(path)` refuses unknown names and values out of range. A setting that is left out keeps its default. The defaults have not been tuned on equipment.

| Setting | Default | Meaning |
|---|---|---|
| `stale_after_ms` | 3000 | age at which data is too old |
| `silence_dbfs` | -50.0 | level below which the audio is silent |
| `silence_hysteresis_db` | 3.0 | how far above it the level must be to end the silence |
| `silence_after_ms` | 5000 | silence that makes a leg failed |
| `switch_hold_off_ms` | 2000 | failure needed before switching |
| `recover_after_ms` | 5000 | good data needed before a failed leg can be used |
| `return_hold_off_ms` | 30000 | good main leg needed before returning to it |
| `min_dwell_ms` | 10000 | time between two automatic switches |
| `automatic_return` | false | return to the main leg by itself |
| `max_automatic_switches` | 3 | automatic switches allowed in the window |
| `flap_window_ms` | 600000 | that window |
| `split_after_ms` | 3000 | disagreement that locks the chain |
| `max_events` | 500 | events kept |
