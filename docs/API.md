# Programming interface

| Function | What it does |
|---|---|
| `contracts.validate(name, value)` | the problems of a value against a schema; an empty list means accepted |
| `contracts.load_schema(name)` | the schema |
| `envelope.make_envelope(msg_type, source, payload, timestamp_ms)` | a message, or `ValueError` when the contract would reject it |
| `envelope.is_expired(message, now_ms)` | whether its `expires_ms` has passed |
| `topics.topic(node_id, msg_type)` | the MQTT topic of a message |
| `topics.subscription_for_all_nodes()` | the subscription of every node |
| `alarms.catalogue()` | the alarm codes with their severity and texts |
| `alarms.alarm_text(code, language)` | the title and action of a code |
| `chain.overall_status(statuses)` | the most severe status of a chain |
| `chain.chain_status(chain_id, stages)` | a `chain_status` value with its overall status |
| `chain.compatible(writer, reader)` | whether a reader of one schema version reads another |
| `redundancy.RedundancyController(chain_id, now_ms)` | selection of the main or backup leg, see [REDUNDANCY.md](REDUNDANCY.md) |
| `redundancy.load_config(path)` | the switch settings |
| `reasons.reason_text(code, language)`, `reasons.describe(reason, language)` | what a reason code of the main and backup chain means |
| `marks.split_simulated(message)`, `marks.mark_simulated(message)` | the mark of a message of simulated readings |
| `languages.station_languages()`, `languages.station_language(code)` | the languages a station may have for days, months and the decimal mark |
| `check.message_problems(message)` | the problems of a whole message: envelope and payload of its channel |

`python -m nexuswave_core.check messages.jsonl` checks one message per line (or the standard input) and ends with 1 when any is refused.

The checker applies `type`, `required`, `properties`, `additionalProperties`, `enum`, `pattern`, `minimum` and `items`; a schema that uses another keyword raises `SchemaError`.
