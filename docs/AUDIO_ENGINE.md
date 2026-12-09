# Audio engine

The signal path is distance acquisition → filtering/prediction → scale mapping → continuous pitch control → FluidSynth SoundFont synthesis → DSP effects → stereo audio output. Recording and spectrum analysis consume processed audio. The design targets 48 kHz with a requested 64-frame block; the actual stream configuration may fall back to larger blocks. At 48 kHz, 64 frames represent 1.33 ms of audio, not measured end-to-end latency.

The design uses alpha-beta filtering, adaptive pitch transitions, layered organ voices, reverb, chorus, delay, drive, compression and limiting. Groovy FX allows per-instrument adjustment. WAV recording uses stereo PCM16. Exact current parameter values are defined in the source modules; no measured latency or numerical equivalence is claimed here.
