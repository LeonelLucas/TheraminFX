# Musical and numerical algorithms

## Ranging and estimation

Firmware computes `distance = duration * 0.0343 / 2` in cm from echo duration in microseconds, assuming 343 m/s. The host accepts 5–50 cm. Temperature compensation is not implemented.

`FiltroAlphaBeta.atualizar` uses constant-velocity prediction: x_pred = x + v·dt; residual e = measurement − x_pred; x = clamp(x_pred + 0.95e, 5, 50); v = clamp(v + 0.18e/dt, −180, 180). dt is clamped to 1–300 ms; a gap over 300 ms resets the estimate. Units are cm and cm/s.

The callback extrapolates using horizon = clamp(age + min(0.15 × estimated sensor interval, 10 ms), 0, 35 ms). The interval estimate is an exponential average (0.90 previous + 0.10 current). Samples aged 300 ms or more are invalid.

## Musical mapping

`obter_indice` computes p = (50 − distance) × N / 45, then clamps int(p) to [0,N−1]. The previous index is retained within [previous−0.18, previous+1+0.18]. Closer hands produce higher notes. `gerar_escala` starts at MIDI 48 + tonic index, repeats intervals across two octaves and appends the final tonic. Pentatonic scales have 11 notes; diatonic and modal scales have 15.

| Scale | Semitone offsets |
|---|---|
| Major pentatonic | 0 2 4 7 9 |
| Minor pentatonic | 0 3 5 7 10 |
| Ionian / major | 0 2 4 5 7 9 11 |
| Dorian | 0 2 3 5 7 9 10 |
| Phrygian | 0 1 3 5 7 8 10 |
| Lydian | 0 2 4 6 7 9 11 |
| Mixolydian | 0 2 4 5 7 9 10 |
| Aeolian / minor | 0 2 3 5 7 8 10 |
| Locrian | 0 1 3 5 6 8 10 |

132 selectable configurations = 12 × (4 conventional + 7 modal). Ionian and Aeolian duplicate conventional major and minor, yielding 108 distinct tonic/interval configurations. Locrian is grouped with minor modes in the UI but has a diminished fifth.

## Continuous pitch

For block duration dt = frames / 48000, portamento time τ varies linearly from 35 ms at rest to 12 ms at 180 cm/s. The update is p ← p + (target−p)(1−exp(−dt/τ)). `math.expm1` improves numerical accuracy for small arguments. Pitch bend is round((p−69+detune)×8192/24), clipped to −8192…8191. Detune is converted from cents to semitones. The equal-tempered reference is f(n)=440×2^((n−69)/12) Hz; actual output uses SoundFont samples, not a sine oscillator.

The expression envelope uses the same exponential update with 8 ms attack and 100 ms release constants; these are time constants, not exact fade completion times. Voices remain active for 600 ms after the last valid presence. Note changes do not retrigger voices while active.

## Complexity

Filtering and index selection are O(1) per update; pitch and expression are O(V) for V active layers. DSP is O(B) per block of B frames, excluding internal FluidSynth work. FFT is O(N log N) for N=8192. These are analytical estimates, not measured runtime.
