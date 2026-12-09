# Architecture

| Module | Responsibility |
|---|---|
| app/state.py | Shared state and FX persistence |
| config/ | Settings, instruments and scales |
| core/ | Audio stream, synthesizer, pitch and filters |
| effects/engine.py | Digital effects |
| hardware/arduino.py | Serial protocol |
| hardware/serial_bridge.py | Windows USB-to-TCP bridge |
| platform_services/ | Folder integration |
| studio/ | Recorder, player and spectrum |
| ui/main_window.py | Graphical interface |
| src/main.cpp | Arduino firmware |

Native mode uses Windows audio and serial directly. Container mode uses TCP `host.docker.internal:7000` for serial, WSLg for display/audio, and directory bind mounts for recordings and FX data. The folder bridge observes a fixed request file and opens the recordings directory on Windows. FX persistence uses a temporary file and atomic replacement within the mounted directory. Mounting the JSON file itself prevents replacement on Linux.

Serial protocol: 9600 baud, newline-delimited distance messages (`Distancia: ... cm`, `Sem resposta`), button events `BTN:n` and `LONG:n`, and display commands in the reverse direction.
