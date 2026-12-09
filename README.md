<p align="center"><img src="docs/images/banner.svg" alt="Theremin — The Groovy Sound Machine" width="100%"></p>

<p align="center"><b>Play without touching.</b><br>Ultrasonic musical instrument · Embedded systems · Digital audio</p>

<p align="center"><img src="https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge" alt="Python"> <img src="https://img.shields.io/badge/Arduino-Uno-00979D?style=for-the-badge" alt="Arduino"> <img src="https://img.shields.io/badge/Docker-WSL2-2496ED?style=for-the-badge" alt="Docker"> <img src="https://img.shields.io/badge/Audio-48_kHz-F00085?style=for-the-badge" alt="Audio"></p>

<p align="center">English · <a href="README.pt-BR.md">Português</a></p>


## 🎹 Software Interface

A psychedelic 1970s-inspired interface featuring ten musical instruments,
customizable scales, Greek modes, WAV recording and real-time spectrum analysis.

<div align="center">
  <img src="docs/images/interface.webp" width="850" alt="TheraminFX main interface">
</div>

## 🎛️ Groovy FX Studio

Real-time audio processing with independent controls for reverb,
delay, chorus, drive and volume, including customizable presets.

<div align="center">
  <img src="docs/images/groovy-fx.webp" width="750" alt="Groovy FX effects panel">
</div>

## 🔌 Hardware Prototype

The physical prototype integrates an Arduino Uno R3, an HC-SR04
ultrasonic sensor, a seven-segment display and a 16-button matrix
keypad for hands-on musical control.

<div align="center">
  <img src="docs/images/hardware.webp" width="850" alt="Working Arduino prototype">
  <p><i>Actual TheraminFX hardware prototype.</i></p>
</div>

## Overview

Theremin is a contactless musical instrument developed by Lucas Leonel. An Arduino Uno measures hand distance using an HC-SR04 ultrasonic sensor. A Python application translates distance into musical pitch, synthesizes sound with FluidSynth and processes audio in real time. A colorful 1970s-inspired interface provides instrument selection, scales, effects and recording. Unlike a traditional electromagnetic theremin, this prototype uses acoustic ranging.

| Instruments | Greek modes | Physical keys | Sample rate |
|:---:|:---:|:---:|:---:|
| 10 | 7 | 16 | 48 kHz |

## Features

- Continuous pitch transitions, distance filtering and musical scale selection.
- Cathedral Organ, Hammond Organ, Rock Organ, Grand Piano, Electric Piano, Ambient Pad, Strings, Synth Lead, Flute and Choir.
- Major/minor pentatonic and diatonic scales, chromatic tonic selection and seven Greek modes (132 selectable scale configurations, including equivalent scales).
- Groovy FX: reverb, delay, chorus, drive and volume controls.
- WAV recording, playback and live spectrum visualization.
- Physical keypad and seven-segment note display.
- Native Windows execution or Docker with WSLg and host bridges.

## Architecture

```mermaid
flowchart LR
 A[HC-SR04 / keypad] --> B[Arduino Uno]
 B <-->|USB serial| C[Windows serial bridge]
 C <-->|TCP 7000| D[Container hardware interface]
 D --> E[Pitch engine]
 E --> F[FluidSynth]
 F --> G[Digital effects]
 G --> H[Audio output via WSLg]
 G --> I[Recorder / spectrum]
 J[Groovy UI] --> E
 J --> G
 J --> K[Shared data and recordings]
 K --> L[Windows folder bridge]
```

## Quick start

On Windows, install Python 3.13, Docker Desktop with WSL2, Ubuntu with WSL integration enabled, and PlatformIO for firmware upload. Connect the Arduino (default COM3), upload `src/main.cpp` using PlatformIO, and install Python requirements on the host. See the [installation guide](docs/INSTALLATION.md) for commands and prerequisites. Launch `Theremin.bat` after building the Docker image from Ubuntu. Native execution additionally requires the Windows FluidSynth distribution.

## Documentation

| Guide | Contents |
|---|---|
| [Installation](docs/INSTALLATION.md) | Native and container setup |
| [Hardware](docs/HARDWARE.md) | Pin mapping and wiring |
| [Controls](docs/CONTROLS.md) | Physical keys and modes |
| [Architecture](docs/ARCHITECTURE.md) | Modules and host integration |
| [Audio engine](docs/AUDIO_ENGINE.md) | Signal path and DSP |
| [Security](docs/SECURITY.md) | Current limitations |
| [Benchmark](docs/BENCHMARK.md) | Planned evaluation |
| [Third-party notices](THIRD_PARTY_NOTICES.md) | Dependencies and licensing |

| [Source code](docs/SOURCE_CODE.md) | Technical implementation |
| [Algorithms](docs/ALGORITHMS.md) | Technical implementation |
| [Firmware](docs/FIRMWARE.md) | Technical implementation |
| [Communication](docs/COMMUNICATION.md) | Technical implementation |
| [Containerization](docs/CONTAINERIZATION.md) | Technical implementation |
| [User interface](docs/USER_INTERFACE.md) | Technical implementation |

## Status

The developer reports successful native and container operation, serial communication, folder integration and FX persistence. Fresh-clone installation and comparative latency benchmarks remain unverified. Actual screenshots and a circuit photograph are included.

## Author

Lucas Leonel · [GitHub](https://github.com/LeonelLucas)

## Contributing and license

See [contribution guide](CONTRIBUTING.md), [MIT license](LICENSE) and [third-party notices](THIRD_PARTY_NOTICES.md).
