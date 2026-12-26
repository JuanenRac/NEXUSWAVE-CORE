# Contracts

All messages use schema version 0.0.1. The JSON schemas in `src/nexuswave_core/schemas/` are the only source of truth; `conformance/` holds examples that must be accepted and rejected.

| Contract | Schema |
|---|---|
| Message envelope | `envelope` |
| Identity and capabilities | `identity`, `capabilities` |
| Health and telemetry | `health`, `telemetry` |
| Status of a signal chain | `chain_status` |
| Commands and alarms | `command`, `alarm` |
| Main and backup chain | `redundancy_status`, `redundancy_event`; rules in [REDUNDANCY.md](REDUNDANCY.md) |
| Configuration scopes and roles | `config`, `node_roles.json` |

The payload of `node.alarm.event` is an `alarm`: `code`, `severity`, `active`, an optional `message` and an optional `node_id`, the node the alarm is about when the sender is not that node. The codes are listed in [ALARM_CODES.md](ALARM_CODES.md).

Channels: `state.heartbeat`, `audio.source.status`, `audio.processing.status`, `audio.mpx.status`, `rds.metadata.update`, `node.config.apply`, `node.config.result`, `node.alarm.event`, `node.capabilities.report`, `node.health.report`, `node.command`, `node.command.result`, `transmitter.status`.

`chain_status` describes an ordered chain of nodes (`chain_id`, optional overall `status`, and `stages` with `node_id`, `role` and `status`). `nexuswave_core.chain.overall_status` takes the most severe stage status; the order of severity and the version compatibility rule are read from `src/nexuswave_core/policy.json`. While the major version is 0, a reader accepts only the same minor version; from 1.0.0 on, the same major version.

The `message` of an alarm raised by simulated readings ends with `[simulated]`. A reader takes the mark off and says "simulated" in its own language; it also reads the older `(simulated)`, which nothing writes any more.

The `reasons` of a leg and the `reason` of a redundancy event are codes (a `reason` may join several with commas); their texts in eight languages are in `redundancy_reasons.json`.

The languages a station may use for the names of days and months are in `station_languages.json`. They are not the languages of the screens, which are eight.

MQTT topics: `nexuswave/<node_id>/<channel with slashes>`.

The payload of the `audio.*.status` channels and of `transmitter.status` is `telemetry` (`node_id`, `metrics` and, when nothing was measured, `simulated: true`).

A node that plays audio from the network may add these metrics to its `audio.mpx.status`. A reader shows the ones that are there; a missing one means it does not apply, not zero.

| Metric | Meaning |
|---|---|
| `sync_error_us` | how far the audio is from its playout time, in microseconds (positive: late); only while the node follows the common clock with a link offset |
| `path_a_up`, `path_b_up` | with two network paths: 1 when the path brought a packet lately, 0 when it is silent |
| `path_a_missed`, `path_b_missed` | packets of the stream that the path never brought, since the node started the stream |
| `path_differential_ms` | how long the slower path last arrived after the faster one |

One path down with the other up is a loss of redundancy, not of audio. The server keeps the last of these readings of each node at `GET /api/v1/network` and, unless that warning is switched off, raises the alarm `network_path_down` while one path is down and the other up.

The nodes raise their own alarms with `node.alarm.event`:

| Code | Raised by | Severity | While |
|---|---|---|---|
| `rds_emergency_warning` | RDS node | `critical` for a warning, `warning` for its test | its RDS settings hold the warning, however it was started |
| `audio_stream_lost` | node that plays audio from the network | `warning` | a stream it has heard stopped arriving |
| `audio_path_a_down`, `audio_path_b_down` | the same, with two network paths | `warning` | that path brings no packet |

`transmitter.status` is the report of the node of a transmitter; its metrics are figures such as `forward_power_w`, `frequency_mhz`, `power_setpoint_w` and `power_max_w`, and `fault_active`, `interlock_open` and `muted` as 0 or 1.

The order `transmitter.power.set` is a `command` with `arguments.power_w` in watts. The node applies its own maximum (it answers `done` with the reason `limited_to_node_maximum`) or refuses with `nack` and the reason: `power_control_off`, `no_node_maximum`, `no_transmitter_adapter`, `invalid_power`, `fault`, `interlock_open` or `muted`. It never switches RF on.

TypeScript types of every schema are in `generated/nexuswave.ts`, written by `python scripts/make_types.py`; a test fails when the file does not match the schemas. Patterns and minimum values are only checked by the schemas, not by the types.
