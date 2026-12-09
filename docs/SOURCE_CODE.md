# Source code reference

This reference is generated from the supplied source snapshot. Links use relative paths and line numbers from that snapshot. Nested UI functions are closures, not public APIs. Signatures describe implementation, not a stable API contract.

## `app/state.py`

- [`fx_validar(d)`](../app/state.py#L56)
- [`fx_salvar()`](../app/state.py#L74)

## `config/instruments.py`



## `config/scales.py`

- [`gerar_escala(tonica, modo, tipo, grego=None)`](../config/scales.py#L22)

## `config/settings.py`



## `core/audio_engine.py`

- [`audio_callback(outdata, frames, time_info, status)`](../core/audio_engine.py#L10)
- [`selecionar_wasapi()`](../core/audio_engine.py#L159)
- [`abrir_audio()`](../core/audio_engine.py#L176)

## `core/filters.py`

- [`limitar(valor, minimo, maximo)`](../core/filters.py#L5)
- [`FiltroAlphaBeta.__init__(self)`](../core/filters.py#L28)
- [`FiltroAlphaBeta.reset(self)`](../core/filters.py#L31)
- [`FiltroAlphaBeta.atualizar(self, medida, agora)`](../core/filters.py#L37)

## `core/pitch.py`

- [`obter_indice(distancia, escala)`](../core/pitch.py#L263)
- [`MotorContinuo.__init__(self)`](../core/pitch.py#L9)
- [`MotorContinuo.aplicar_pitch(self)`](../core/pitch.py#L28)
- [`MotorContinuo.aplicar_expressao(self)`](../core/pitch.py#L64)
- [`MotorContinuo.iniciar(self, nota, agora)`](../core/pitch.py#L92)
- [`MotorContinuo.desligar(self)`](../core/pitch.py#L121)
- [`MotorContinuo.obter_portamento(self, velocidade)`](../core/pitch.py#L138)
- [`MotorContinuo.atualizar(self, nota, velocidade, presente, frames, agora)`](../core/pitch.py#L168)

## `core/synthesizer.py`

- [`configurar_efeitos()`](../core/synthesizer.py#L31)
- [`configurar_camadas(sfid)`](../core/synthesizer.py#L82)
- [`iniciar_orgao()`](../core/synthesizer.py#L178)
- [`aplicar_preset(nome)`](../core/synthesizer.py#L216)

## `effects/engine.py`

- [`fx_atualizar_synth()`](../effects/engine.py#L8)
- [`MotorEfeitos.__init__(self)`](../effects/engine.py#L23)
- [`MotorEfeitos.processar(self, samples, frames)`](../effects/engine.py#L79)

## `hardware/arduino.py`

- [`indicar_display(comando, permanente=False)`](../hardware/arduino.py#L14)
- [`codigo_nota(nome)`](../hardware/arduino.py#L18)
- [`leitura_serial(arduino)`](../hardware/arduino.py#L22)

## `hardware/serial_bridge.py`

- [`atender(cliente)`](../hardware/serial_bridge.py#L10)
- [`main()`](../hardware/serial_bridge.py#L65)

## `platform_services/folders.py`

- [`abrir_pasta(pasta)`](../platform_services/folders.py#L7)

## `studio/player.py`

- [`PlayerWav.__init__(self, audio)`](../studio/player.py#L4)
- [`PlayerWav.renderizar(self, outdata)`](../studio/player.py#L10)

## `studio/recorder.py`

- [`GravadorWav.__init__(self)`](../studio/recorder.py#L11)
- [`GravadorWav.iniciar(self)`](../studio/recorder.py#L18)
- [`GravadorWav.capturar(self, audio)`](../studio/recorder.py#L50)
- [`GravadorWav.parar(self)`](../studio/recorder.py#L64)
- [`GravadorWav.aguardar(self)`](../studio/recorder.py#L71)

## `studio/spectrum.py`

- [`EspectroAudio.__init__(self, tamanho=8192)`](../studio/spectrum.py#L5)
- [`EspectroAudio.capturar(self, audio)`](../studio/spectrum.py#L11)
- [`EspectroAudio.amostra(self)`](../studio/spectrum.py#L29)

## `theremin.py`



## `ui/main_window.py`

- [`main()`](../ui/main_window.py#L19)
- [`BotaoRetro.__init__(self, parent, text, command, **kw)`](../ui/main_window.py#L91)
- [`BotaoRetro.configurar(self, **kw)`](../ui/main_window.py#L107)
- [`BotaoRetro.mudar_hover(self, valor)`](../ui/main_window.py#L117)
- [`BotaoRetro.foco(self, valor)`](../ui/main_window.py#L120)
- [`BotaoRetro.apertar(self, event)`](../ui/main_window.py#L123)
- [`BotaoRetro.soltar(self, event)`](../ui/main_window.py#L128)
- [`BotaoRetro.ativar(self, event=None)`](../ui/main_window.py#L134)
- [`BotaoRetro.desenhar(self)`](../ui/main_window.py#L138)
- [`main / recorte_fundo(widget)`](../ui/main_window.py#L40)
- [`main / fundo_canvas(canvas)`](../ui/main_window.py#L52)
- [`main / fundo_frame(frame)`](../ui/main_window.py#L58)
- [`main / frame_retro(parent)`](../ui/main_window.py#L70)
- [`main / fonte(*nomes)`](../ui/main_window.py#L75)
- [`main / label(parent, text='', **kw)`](../ui/main_window.py#L80)
- [`main / action(parent, text, command, **kw)`](../ui/main_window.py#L165)
- [`main / ajustar_viewport(e)`](../ui/main_window.py#L180)
- [`main / repintar_fundo()`](../ui/main_window.py#L186)
- [`main / agendar_fundo(event=None)`](../ui/main_window.py#L197)
- [`main / atualizar_scroll(*args)`](../ui/main_window.py#L202)
- [`main / arredondado(canvas, x1, y1, x2, y2, r, **kw)`](../ui/main_window.py#L213)
- [`main / painel_redondo(parent, cor, raio=22, padx=16, pady=8)`](../ui/main_window.py#L216)
- [`main / pintar_banner(event)`](../ui/main_window.py#L235)
- [`main / abrir_fx()`](../ui/main_window.py#L269)
- [`main / atualizar_botoes()`](../ui/main_window.py#L407)
- [`main / selecionar(nome)`](../ui/main_window.py#L415)
- [`main / fechar()`](../ui/main_window.py#L441)
- [`main / verificar()`](../ui/main_window.py#L465)
- [`main / mudar_escala(*args)`](../ui/main_window.py#L491)
- [`main / grupo_grego(numero)`](../ui/main_window.py#L497)
- [`main / mostrar_menu()`](../ui/main_window.py#L500)
- [`main / alternar_menu()`](../ui/main_window.py#L504)
- [`main / proximo_grego()`](../ui/main_window.py#L528)
- [`main / atualizar_timer()`](../ui/main_window.py#L538)
- [`main / alternar_gravacao()`](../ui/main_window.py#L548)
- [`main / processar_botoes()`](../ui/main_window.py#L575)
- [`main / fundo_visor(canvas, cor, raio)`](../ui/main_window.py#L677)
- [`main / ajustar_visor(event)`](../ui/main_window.py#L692)
- [`main / abrir_gravacoes()`](../ui/main_window.py#L706)
- [`main / escolher_gravacao()`](../ui/main_window.py#L715)
- [`main / parar_player()`](../ui/main_window.py#L727)
- [`main / tocar_player()`](../ui/main_window.py#L737)
- [`main / verificar_player()`](../ui/main_window.py#L770)
- [`main / atualizar_espectro()`](../ui/main_window.py#L792)
