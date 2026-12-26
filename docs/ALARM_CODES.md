# Alarm codes

The catalogue is `src/nexuswave_core/alarm_codes.json`: each code has its usual severity and a title and an action in English, Spanish, German, French, Italian, Japanese, Chinese and European Portuguese. Programs that show alarms carry a copy of it. A code that is not in the catalogue is shown as it is.

| Code | Severity | Title |
|---|---|---|
| `chain_degraded` | warning | Signal chain stage degraded |
| `chain_fault` | critical | Signal chain stage failed |
| `level_silence` | critical | Silence on the audio |
| `level_high` | warning | Audio level too high |
| `deviation_high` | critical | Frequency deviation over the limit |
| `pilot_low` | warning | Stereo pilot too low |
| `pilot_high` | warning | Stereo pilot too high |
| `rds_low` | warning | RDS injection too low |
| `rds_high` | warning | RDS injection too high |
| `temperature_high` | warning | Temperature too high |
| `buffer_low` | warning | Audio buffer almost empty |
| `buffer_high` | warning | Audio buffer almost full |
| `rtp_loss_high` | warning | Too many network packets lost |
| `clock_drift_high` | warning | Clock drift too large |
| `telemetry_lost` | critical | No data from the node |
| `report_attention` | warning | A scheduled report needs attention |
| `report_failed` | warning | A scheduled report was not written |
| `network_path_down` | warning | One network path is down |
| `rds_emergency_warning` | critical | RDS emergency warning held by the node |
| `audio_stream_lost` | warning | Network audio stopped arriving |
| `audio_path_a_down` | warning | Network audio path A is down |
| `audio_path_b_down` | warning | Network audio path B is down |
