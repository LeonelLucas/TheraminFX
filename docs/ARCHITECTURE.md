# Architecture

TheraminFX separates acquisition, musical control, synthesis, DSP, studio services and presentation. The entry point `theremin.py` creates the pitch engine, effects engine, recorder and spectrum buffer before calling the Tkinter UI.

```mermaid
flowchart TD
  A[HC-SR04 and keypad] --> B[Arduino firmware]
  B <-->|Serial 9600| C[Serial reader]
  C --> D[Shared sensor state]
  C --> E[Button queue]
  E --> F[Tkinter main thread]
  F --> G[Scale and FX targets]
  D --> H[Audio callback]
  G --> H
  H --> I[Continuous pitch and FluidSynth]
  I --> J[DSP]
  J --> K[Audio output]
  J --> L[Recorder queue]
  L --> M[WAV writer thread]
  J --> N[Spectrum ring buffer]
  N --> F
```

| Module | Responsibility |
|---|---|
| `app/state.py` | Shared state, events, FX validation and persistence |
| `config/` | Constants, MIDI layers, scale intervals |
| `core/` | Filtering, pitch, synthesis, audio callback |
| `effects/engine.py` | FX updates and block DSP |
| `hardware/` | Serial parsing and Windows TCP bridge |
| `studio/` | Recording, playback and spectrum buffer |
| `ui/main_window.py` | Tkinter controls, presets, menus and lifecycle |
| `platform_services/` | Host folder integration |
| `src/main.cpp` | Arduino firmware |

## Concurrency and lifecycle

Tkinter owns UI updates. The serial thread publishes a sensor tuple and enqueues button events; the GUI polls buttons every 10 ms, up to 16 per invocation. The PortAudio callback consumes the latest sensor state and FX targets. Recording uses a bounded queue and a separate non-daemon writer. FFT work runs in the UI every 40 ms. These are cooperative soft real-time mechanisms, not a hard real-time guarantee. Shared mutable state is not protected by one global lock; review ownership when extending the code.

Startup initializes the synthesizer, opens the serial URL, waits two seconds, clears input, starts the serial thread and opens audio. Shutdown signals the event, stops audio, finalizes recording and releases serial and synthesizer resources. Instrument changes stop and restart the stream around preset application.

See [source reference](SOURCE_CODE.md), [algorithms](ALGORITHMS.md) and [containerization](CONTAINERIZATION.md).
