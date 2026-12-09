# Third-party notices

The project code and third-party assets have separate licensing terms. Do not apply the project code license to the SoundFont or third-party libraries.

- **GeneralUser GS 2.0.3**, S. Christian Collins: `piano.sf2` matches the local original bank by SHA-256 `9575028c7a1f589f5770fccc8cff2734566af40cd26ed836944e9a5152688cfe`. See [license](licenses/GeneralUser-GS.txt) and [upstream](https://github.com/mrbumpy409/GeneralUser-GS). The author notes uncertainty about some sample origins.
- **FluidSynth 2.6.3** (native Windows): [upstream](https://github.com/FluidSynth/fluidsynth), [license](licenses/FluidSynth-LGPL.txt).
- **SDL 3.2.10** (native distribution): [upstream](https://github.com/libsdl-org/SDL), [license](licenses/SDL3.txt).
- **libsndfile 1.2.2** (native distribution): [upstream](https://github.com/libsndfile/libsndfile), [license](licenses/libsndfile-LGPL.txt).

Native binary packages are acquired from upstream rather than republished here. Docker installs Linux distribution packages, whose versions may differ from Windows. Python dependencies are listed in requirements.txt; their own license terms apply. Review corresponding source and notices before redistributing binary bundles or built container images.
