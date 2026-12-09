# Benchmark plan (not measured)

Compare native Windows WASAPI and Docker/WSLg on the same host, firmware, SoundFont, instrument, FX preset and output device. Record OS, CPU, Python, FluidSynth, audio backend, actual block size and sample rate. Warm up, repeat independent runs, and report median, p95, p99 and maximum with sample counts.

| Metric | Proposed measurement |
|---|---|
| Sensor interval | Timestamp consecutive received measurements |
| Callback service time | Monotonic timestamps around callback work; buffer results outside callback |
| Audio underflows | `state.falhas_audio`, distinguishing oversized blocks where possible |
| End-to-end latency | External synchronized motion/trigger and audio capture |
| Recording loss | Queue overflow count plus independent frame accounting |
| CPU and memory | Host and container process statistics |

The nominal 60 ms sensor interval, 1.33 ms nominal 64-frame audio block and 35 ms maximum prediction horizon are configuration values, not measured latency. Do not add them to claim a measured total. Include idle and active motion, each instrument, FX on/off and recording/playback conditions. Save raw data and analysis scripts separately. No benchmark results are available in the supplied snapshot.
