# Changelog

## [Unreleased]

- Shared project tool: `ctest` runs with `--no-tests=error`, so a test build that registers no test fails instead of passing.
- The changelog is no longer merged with `merge=union`, which left entries repeated or in the wrong section.
- Alarm catalogue: `rds_emergency_warning` of an RDS node and `audio_stream_lost`, `audio_path_a_down` and `audio_path_b_down` of a node that plays audio from the network, with title and action in the eight languages.
- Contract of the alarms of the nodes: when each of the four is raised and with which severity, with accepted examples.

## [0.0.5] - Redundancy reasons, notices and network alarm codes, and more station languages

- Reason codes of the main and backup chain: a catalogue with their texts in the eight languages (`redundancy_reasons.json`, `reasons.reason_text`, `reasons.describe`), so a screen need not show the codes.
- Mark of simulated messages: one definition, `[simulated]`, with `marks.split_simulated` and `marks.mark_simulated`; the older `(simulated)` is read and never written.
- Station languages: the list of languages a station may use for the names of days and months and for its decimal mark, European ones included (`station_languages.json`).
- Checker of messages: `python -m nexuswave_core.check` refuses what the envelope or the payload of its channel does not allow, line by line, for whoever writes a node or a service.
- Alarm catalogue: `report_attention` and `report_failed` of the scheduled reports, and `network_path_down` for one of two network paths that is silent, with title and action in the eight languages.
- Contract of the readings of audio from the network: the metrics of `audio.mpx.status` for the common playout time (`sync_error_us`) and for two network paths (`path_a_up`, `path_b_up`, `path_a_missed`, `path_b_missed`, `path_differential_ms`), with an accepted example.
- `is_expired` takes a message whose `expires_ms` is not a whole number as expired, instead of failing or letting it pass.
- Main and backup chain: a controller keeps the reports of at most 16 other controllers, and a controller identifier is a text of 1 to 64 characters.
- The shipped policy file is read once, not at every status.
- More tests for these limits.

## [0.0.4] - Transmitter status contract and stricter topics

- `topic()` refuses a message type that holds anything but its dotted parts, so no `/`, `+` or `#` can reach an MQTT topic.
- Main and backup chain: an observation whose `on_air` is not true or false, or whose level is not a number, is refused; a text such as `"false"` used to count as on air.
- More tests: refused observations and topics, release and unlock with nothing to do, and the limits of the envelope.
- New message type `transmitter.status` in the envelope, the report of the node of a transmitter; the contracts page also describes the order `transmitter.power.set` and its answers. Contract only: nothing here switches RF on.
- CI: a push starts the workflows only on `main`, so a pull request is no longer checked twice.
- Telemetry takes an optional `simulated` (true when nothing was measured), the mark that NEXUSWAVE-MONITORING already reads.
### Changed

- README (eight languages): the sections on what the repository does today and the number of automated tests are up to date.
- Project manifest: `evidence` is now `simulator`, from `tests/test_redundancy.py` (injected faults on a simulated clock). The maturity does not change; nothing has run on hardware.

## [0.0.3] - Alarm catalogue and main and backup chain for simulation

- CodeQL workflow: newer pinned version of the CodeQL action.
- The project manifest and the texts of the README files (eight languages) describe what the repository does today in place of calling it a skeleton.
- README (eight languages): the quick facts give the number of automated tests. The list of repositories includes NEXUSWAVE-IOS.
- README in eight languages brought up to date with what is on `main`, generated from NEXUSWAVE-DOCS.

- Main and backup chain, for simulation (`nexuswave_core.redundancy`, `docs/REDUNDANCY.md`): health of each leg, switching with hold-off, hysteresis, minimum time between switches and a lock against flapping, manual override, detection of split brain and an event log; schemas `redundancy_status` and `redundancy_event`; thresholds in `redundancy.json`. It only selects a leg and never switches RF on. Tested with injected faults (link loss, silent audio, stale data, split brain), not with equipment.
- README (eight languages): mention the alarm catalogue and the node an alarm is about. The repository structure figure is up to date.
- Alarm catalogue (`alarm_codes.json`, `nexuswave_core.alarms`): the codes with their usual severity and a title and an action in eight languages, listed in `docs/ALARM_CODES.md`.
- The `alarm` schema takes an optional `node_id`, for an alarm raised about a node by another program.
- Conformance examples, accepted and rejected, for every schema (alarm, capabilities, configuration, health and telemetry had none), with a test that requires both for each one.
- Documentation of installation, programming interface, security and tests (`docs/`).
- TypeScript types of the contracts (`generated/nexuswave.ts`), written from the JSON schemas by `scripts/make_types.py`, with a test that fails when they are out of date.

## [0.0.2] - First release

- Manual build workflow (`.github/workflows/package-build.yml`): the Python wheel, with `SHA256SUMS`, a build manifest and a build-provenance attestation. It signs and publishes nothing.

- Fixed: `parse_version` accepted a version followed by a line break and digits of other scripts (for example Arabic-Indic digits); only ASCII digits are read and the whole text must match.
- The schema checker refuses a schema that uses a keyword it does not apply (`SchemaError`), so a rule is never skipped in silence.
- Tests of the strict reading of versions and of the refusal of unsupported schema keywords.
- Fixed: `topic()` accepted a node id ending in a line break or holding characters other than lower-case letters, digits and hyphens (spaces, capitals, dots, control characters); the whole id must now match `[a-z0-9-]+`.
- Tests of the contract limits: identifier length and shape, integer boundaries, non-object values, required and unknown fields, envelope expiry boundary and topic names.
- Fixed: an identifier ending in a line break (for example `mpx-1` followed by a newline) was accepted by the pattern check; patterns now must match the whole value.
- README (eight languages) regenerated from the shared source: the overview now states the chain status contract and the schema version compatibility check.
- New `chain_status` schema for the status of a signal chain, with accepted and rejected conformance examples.
- `nexuswave_core.chain`: overall status of a chain (most severe stage), builder of `chain_status` messages and a schema version compatibility check; the severity order and the compatibility rule are read from the new `policy.json` file.
- Tests of the chain status and of the version compatibility, all deterministic and without hardware.
- The project manifest states its level of evidence (`evidence`: `none`, nothing has been shown to work on a bench or in use) and whether the repository depends on hardware (`hardware_bound`: `false`).

### Changed

- The banner has the same composition as in the sister ecosystem: the emblem on the left, the name, the group and the technologies.
- The name and e-mail of the author are now in the file headers and in an author section of the README in the eight languages.
- The shared validator requires `evidence` and `hardware_bound` in the project manifest.
- The workflows use the newer pinned versions of the actions they call.

## [0.0.1]

- Repository skeleton: manifest, documentation in eight languages, shared checks and CI.
- Shared contracts, models and schemas: first minimal structure with its tests.
