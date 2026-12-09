# Installation

## Windows prerequisites

Python 3.13 (64-bit), Git, PlatformIO, Arduino Uno on COM3, Docker Desktop with WSL2, Ubuntu and enabled Docker Desktop Ubuntu integration. The launcher currently assumes the standard per-user Python 3.13 installation and Ubuntu distribution name; adjust local paths if necessary.

From PowerShell in the cloned project:

```powershell
python -m pip install -r requirements.txt
```

Use the same Python interpreter as the launcher. Upload firmware using PlatformIO (close any serial monitor or bridge first). Keep `piano.sf2` at the project root. The shared `data/groovy_fx.json` contains initial FX settings and `gravacoes/` holds recordings.

## Docker

Open Ubuntu WSL, change into the project directory under `/mnt/c/`, and run:

```bash
docker compose build
```

Return to Windows and double-click `Theremin.bat`. It starts the host bridges and Docker Compose. WSLg must expose its X11 and PulseAudio sockets. The Windows serial bridge must have access to COM3. Do not run a second serial client simultaneously.

## Native Windows

Download the official [FluidSynth 2.6.3 release](https://github.com/FluidSynth/fluidsynth/releases/tag/v2.6.3), select the Windows x64 cpp11 archive, and extract it under `fluidsynth/` so the DLL is discoverable by the synthesizer module. This is not needed for Docker. Then run:

```powershell
python theremin.py
```

A fresh-clone installation and automated dependency download have not yet been tested. The current guide uses manual acquisition of the official native binary package.

## Troubleshooting

- COM3 busy: close the serial monitor and any other bridge. Native mode can override `THEREMIN_SERIAL`; the Windows bridge currently hardcodes COM3.
- GUI/audio unavailable: verify WSLg X11 and PulseAudio sockets and Docker Ubuntu integration.
- FX save error: ensure `data/` exists and mount the directory, not the individual JSON file.
- The Docker image must contain `piano.sf2`; check the build context and ignore rules.
- Fresh-clone verification remains pending; the source archive does not include the SoundFont or data file, so this documentation review cannot verify their contents.
