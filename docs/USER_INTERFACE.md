# User interface

![Main window](images/interface.webp)

`ui/main_window.py` builds the Tkinter interface in `main()`. Pillow creates the procedural wallpaper and antialiased custom controls. The main window has a scrollable upper area and a recorder section with a timer and live spectrum. Ten instrument buttons select presets. Tonic, major/minor, scale and modal selection update the shared scale tuple.

![Groovy FX](images/groovy-fx.webp)

`abrir_fx` creates the effect rack. `alterar` updates the target parameters; `fx_validar` rejects non-finite values and clamps ranges. `fx_salvar` persists per-instrument settings and named presets in `data/groovy_fx.json` via a temporary file and replace. Missing or invalid JSON falls back to factory values. The data directory must exist when saving.

`alternar_menu` enters or confirms modal selection; `proximo_grego` cycles 1–7. The physical event queue is processed by `processar_botoes`. During modal selection, other physical keys are ignored. The recording timer updates every 100 ms, as does playback completion checking. The FFT display updates every 40 ms. See [controls](CONTROLS.md) and [source reference](SOURCE_CODE.md).
