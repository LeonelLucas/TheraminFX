# Audio engine and DSP

`core/audio_engine.py` requests stereo float32 output at 48 kHz. WASAPI exclusive mode tries 64, 128 and 256 frames; shared WASAPI repeats those sizes. Default-device fallback tries 128, 256 and 512 frames. A 64-frame block is 1.33 ms; the Linux fallback starts at 2.67 ms. Neither number is end-to-end latency. The callback counts underflows, rejects blocks above 4096 frames, and records exceptions in shared state.

## Synthesis

`iniciar_orgao` loads `piano.sf2`, sets gain 0.16, configures effects and MIDI layers, and warms up with four nominal blocks. `aplicar_preset` silences previous channels with CC120, replaces layers and resets the pitch engine. A layer tuple is `(channel, MIDI program, transpose, volume, pan, detune cents)`. Cathedral Organ has nine layers; the other presets have one to three. MIDI CC11 controls expression.

## Signal processing

1. FluidSynth generates interleaved stereo samples, including its reverb and chorus.
2. `MotorEfeitos.processar` converts to float32 using volume/32768. Volume, drive, delay mix, feedback and delay time are smoothed with a 25 ms exponential time constant.
3. Circular stereo delay uses cross-channel feedback, with a buffer of 76,096 frames and a minimum delay of 4096 frames. The configured delay time range is 0.09–1.5 s; feedback is bounded at 0.85.
4. Drive blends the dry signal with tanh((1+12d)×signal), where d is the drive control.
5. Mid/side widening: M=(L+R)/2, S=0.75(L−R), output M±S.
6. Stereo-linked peak compression uses threshold 0.35, ratio 2.5:1, attack 5 ms and release 80 ms. For peak p above threshold T, target gain is (T+(p−T)/ratio)/p.
7. Soft limiting applies 0.95×tanh(signal/0.95).

The effect engine reuses NumPy work buffers; this reduces allocations but does not make Python or FluidSynth allocation-free. Reverb/chorus setters are invoked when target values change, without the same explicit smoothing used for the five DSP parameters.

## Studio

`GravadorWav` queues copies of processed blocks (capacity 2048 blocks), converts to little-endian signed PCM16 and writes stereo 48 kHz WAV. Queue overflow increments lost-frame count; lock contention can also skip a block without incrementing that count. `PlayerWav` renders preloaded samples through the same stream, bypassing live synthesis and DSP. Only stereo PCM16 48 kHz WAV is accepted by the UI; long files consume RAM.

`EspectroAudio` stores 8192 mono samples obtained by averaging channels. A sequence counter detects overlapping writes during snapshots. The UI applies a Hann window, real FFT, amplitude normalization and 40 logarithmic bands from 20 Hz to 20 kHz. Bin spacing is 5.86 Hz; window duration is 170.67 ms. The display uses peak magnitudes, a −72 dB visual floor and decay factor 0.82 per update; it is not a calibrated sound level meter.
