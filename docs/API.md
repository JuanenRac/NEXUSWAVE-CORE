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

The checker applies `type`, `required`, `properties`, `additionalProperties`, `enum`, `pattern`, `minimum` and `items`; a schema that uses another keyword raises `SchemaError`.
