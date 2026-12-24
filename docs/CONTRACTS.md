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

MQTT topics: `nexuswave/<node_id>/<channel with slashes>`.

The payload of the `audio.*.status` channels and of `transmitter.status` is `telemetry` (`node_id`, `metrics` and, when nothing was measured, `simulated: true`).

`transmitter.status` is the report of the node of a transmitter; its metrics are figures such as `forward_power_w`, `frequency_mhz`, `power_setpoint_w` and `power_max_w`, and `fault_active`, `interlock_open` and `muted` as 0 or 1.

The order `transmitter.power.set` is a `command` with `arguments.power_w` in watts. The node applies its own maximum (it answers `done` with the reason `limited_to_node_maximum`) or refuses with `nack` and the reason: `power_control_off`, `no_node_maximum`, `no_transmitter_adapter`, `invalid_power`, `fault`, `interlock_open` or `muted`. It never switches RF on.

TypeScript types of every schema are in `generated/nexuswave.ts`, written by `python scripts/make_types.py`; a test fails when the file does not match the schemas. Patterns and minimum values are only checked by the schemas, not by the types.
