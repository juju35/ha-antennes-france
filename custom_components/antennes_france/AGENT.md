# Mobile Antennas France — Agent Context

## Purpose
Mobile antennas around a point in France, from the open data of the ANFR: sites, 5G sites, operators and the nearest one.

## Architecture

```
custom_components/antennes_france/
├── __init__.py       # Setup, unload
├── client.py         # What is asked to the service, and the reading of its answer (pure functions)
├── coordinator.py    # Polling; the reader in `entry.runtime_data`
├── config_flow.py    # Setup
├── sensor.py         # The sensors
├── diagnostics.py    # Counts only, nothing personal
├── const.py          # Constants, VERSION
└── icons.json        # Icons of the sensors
```

## Rules
- Read the root `CLAUDE.md` first.
- Your point and your radius are sent to the ANFR; the diagnostics hold neither.
- The ANFR publishes one line per system (operator, generation, band). The lines are read page by page, then gathered by site.
- The answers are bounded (`MAX_BYTES`, `TIMEOUT`) and anything unexpected raises `UpdateFailed`: never an empty result shown as a real one.
- The tests mock the service: never call it from a test.
