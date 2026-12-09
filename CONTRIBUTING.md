# Contributing

Use a feature branch and small commits. Preserve the serial protocol and existing instrument behavior unless the change explicitly requires a migration. Keep GUI work on the Tkinter thread and avoid blocking I/O in the audio callback. Document changes to pin assignments, FX ranges and platform assumptions. Do not commit recordings, native binaries or secrets.

Before opening a pull request, run `python -m compileall -q app config core effects hardware platform_services studio ui theremin.py`, build firmware with `pio run`, and test the relevant native or Docker path. These are suggested checks, not an existing automated test suite. Include hardware test conditions and actual results; mark untested paths explicitly. See [benchmark plan](docs/BENCHMARK.md).
