<p align="center"><img src="docs/images/banner.svg" alt="Theremin" width="100%"></p>

<p align="center"><b>Toque sem tocar.</b><br><a href="README.md">English</a> · Português</p>

## Apresentação

Desenvolvido por Lucas Leonel, o Theremin é um instrumento musical sem contato que utiliza um Arduino Uno e um sensor ultrassônico HC-SR04 para medir a distância da mão. O software Python transforma essa distância em notas, sintetiza áudio com FluidSynth e aplica efeitos digitais em tempo real. Diferentemente do theremin eletromagnético tradicional, este protótipo utiliza medição acústica. A interface tem inspiração psicodélica dos anos 1970.

| Instrumentos | Modos gregos | Botões físicos | Áudio |
|:---:|:---:|:---:|:---:|
| 10 | 7 | 16 | 48 kHz |

## Funcionalidades

- Transições contínuas de altura, filtragem de distância e seleção de escalas.
- Órgãos Cathedral, Hammond e Rock; Grand Piano, Electric Piano, Ambient Pad, Strings, Synth Lead, Flute e Choir.
- Escalas pentatônicas e diatônicas maiores/menores, 12 tônicas e sete modos gregos: 132 configurações selecionáveis, incluindo equivalências.
- Groovy FX: reverb, delay, chorus, drive e volume.
- Gravação WAV, reprodução e espectro em tempo real.
- Teclado físico e display de sete segmentos.
- Execução nativa no Windows ou container Docker integrado ao WSLg.

## Interface e protótipo

![Interface principal](docs/images/interface.webp)

![Groovy FX](docs/images/groovy-fx.webp)

![Protótipo físico](docs/images/hardware.webp)

## Arquitetura

```mermaid
flowchart LR
 A[Sensor e teclado] --> B[Arduino]
 B <-->|USB| C[Ponte serial Windows]
 C <-->|TCP| D[Container]
 D --> E[Síntese e efeitos]
 E --> F[Áudio WSLg]
 E --> G[Gravação e espectro]
 D --> H[Dados compartilhados]
 H --> I[Ponte de pastas Windows]
```

## Instalação e documentação

Consulte os guias técnicos (em inglês):

- [Instalação](docs/INSTALLATION.md)
- [Hardware e pinagem](docs/HARDWARE.md)
- [Controles](docs/CONTROLS.md)
- [Arquitetura](docs/ARCHITECTURE.md)
- [Motor de áudio](docs/AUDIO_ENGINE.md)
- [Segurança](docs/SECURITY.md)
- [Benchmark](docs/BENCHMARK.md)
- [Créditos e licenças](THIRD_PARTY_NOTICES.md)

- [Referência do código](docs/SOURCE_CODE.md)
- [Algoritmos](docs/ALGORITHMS.md)
- [Firmware](docs/FIRMWARE.md)
- [Comunicação](docs/COMMUNICATION.md)
- [Containerização](docs/CONTAINERIZATION.md)
- [Interface gráfica](docs/USER_INTERFACE.md)
- [Contribuição](CONTRIBUTING.md)
- [Licença MIT](LICENSE)

## Estado atual

Execução nativa e containerizada, comunicação serial, abertura de pastas e persistência de efeitos confirmadas pelo desenvolvedor. Instalação em uma máquina limpa e benchmark comparativo ainda pendentes. Capturas reais e fotografia do circuito estão incluídas.

**Autor:** [Lucas Leonel](https://github.com/LeonelLucas).
