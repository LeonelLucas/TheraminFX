# Containerization

The Dockerfile uses `python:3.13-slim-bookworm`, installs Linux FluidSynth, PortAudio, ALSA, Tk, X11, GL and PulseAudio utilities, installs Python requirements and copies the project into `/app`. It starts `python theremin.py`. Linux library versions are resolved by apt, not pinned to the Windows FluidSynth 2.6.3 version.

```mermaid
flowchart LR
 subgraph Windows
 A[Arduino COM3] <--> B[Serial bridge TCP 7000]
 C[Explorer] <-- D[Folder bridge]
 E[Theremin.bat / PowerShell]
 end
 subgraph WSL2 / Docker
 F[Python application]
 G[WSLg X11 and PulseAudio]
 H[Shared recordings and FX data]
 F --> G
 F <--> H
 end
 B <--> F
 H --> D
 E --> F
```

Compose sets `THEREMIN_SERIAL`, `THEREMIN_DOCKER`, `DISPLAY=:0` and `PULSE_SERVER=unix:/mnt/wslg/PulseServer`. Bind mounts expose recordings, data, ALSA configuration and WSLg sockets. ALSA routes to PulseAudio. FX persistence uses a temporary file and atomic replacement within the mounted data directory; mounting the JSON alone prevents that replacement on some systems.

`Theremin.bat` invokes `start_theremin.ps1`, which acquires a named mutex, checks Python and bridge files, starts Docker Desktop, polls Docker/WSLg readiness, checks port 7000, starts both bridges and runs Compose. Its finally block brings Compose down and terminates its own bridge processes. It assumes Ubuntu and a standard per-user Python 3.13 path. It derives the WSL working directory using `pwd`; verify this on other installations.

`abrir_pasta` creates `.open_folder` in container mode; the Windows folder bridge polls every 200 ms, deletes the marker and opens Explorer. Native mode uses the platform's folder opener. No Docker socket is mounted into the application. The current container is not hardened or fully portable to arbitrary hosts.
