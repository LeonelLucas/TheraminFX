from app import state
from config.settings import *
import time
import sounddevice as sd
from core.filters import limitar
from core.pitch import obter_indice
from effects.engine import fx_atualizar_synth


def audio_callback(
    outdata,
    frames,
    time_info,
    status
):

    # Estado compartilhado em app.state
    # Estado compartilhado em app.state
    # Estado compartilhado em app.state

    player = state.player_wav
    if player is not None:
        player.renderizar(outdata)
        state.espectro_audio.capturar(outdata)
        return

    if status.output_underflow:

        state.falhas_audio += 1

    if frames > MAX_FRAMES:

        outdata.fill(0)

        state.falhas_audio += 1

        return

    try:

        posicao, velocidade, timestamp, ativo = (
            state.estado_sensor
        )

        agora = time.perf_counter()

        idade = agora - timestamp

        presente = (
            ativo and idade < TIMEOUT_SENSOR
        )

        nota = state.motor_continuo.pitch_alvo

        # ==================================
        # PREDICAO ADAPTATIVA
        # ==================================

        if presente:

            compensacao = min(

                state.intervalo_sensor * 0.15,

                0.010

            )

            horizonte = limitar(

                idade + compensacao,

                0.0,

                PREDICAO_MAX

            )

            prevista = limitar(

                posicao + velocidade * horizonte,

                DIST_MIN,

                DIST_MAX

            )

            escala = state.ESCALA_ATUAL
            if escala != state.ESCALA_PROCESSADA:
                state.indice_atual = -1
                state.ESCALA_PROCESSADA = escala
            state.indice_atual = obter_indice(prevista, escala)
            nota = escala[state.indice_atual]
            state.nota_display = nota

        else:

            state.indice_atual = -1
            state.nota_display = None

        # ==================================
        # MOTOR CONTINUO
        # ==================================

        # Nao executa noteoff/noteon
        # durante mudancas de nota.

        state.motor_continuo.atualizar(

            nota,

            velocidade,

            presente,

            frames,

            agora

        )

        # ==================================
        # SINTESE MULTICAMADAS
        # ==================================

        fx_atualizar_synth()
        samples = state.synth.get_samples(frames)

        # ==================================
        # EFEITOS
        # ==================================

        outdata[:] = state.motor_efeitos.processar(

            samples,

            frames

        )
        state.gravador.capturar(outdata)
        state.espectro_audio.capturar(outdata)

    except Exception as erro:

        outdata.fill(0)

        state.erro_audio = str(erro)

        state.encerrar.set()

        raise sd.CallbackAbort


# ==========================================
# SELECAO DO WASAPI
# ==========================================

def selecionar_wasapi():

    for api in sd.query_hostapis():

        if "WASAPI" in api["name"].upper():

            dispositivo = api[
                "default_output_device"
            ]

            if dispositivo >= 0:

                return dispositivo

    return None


def abrir_audio():

    dispositivo = selecionar_wasapi()

    configuracoes = []

    if dispositivo is not None:

        if WASAPI_EXCLUSIVO:

            configuracoes.extend([

                (dispositivo, BLOCK_SIZE, True),
                (dispositivo, 128, True),
                (dispositivo, 256, True)

            ])

        configuracoes.extend([

            (dispositivo, BLOCK_SIZE, False),
            (dispositivo, 128, False),
            (dispositivo, 256, False)

        ])

    configuracoes.extend([

        (None, 128, False),
        (None, 256, False),
        (None, 512, False)

    ])

    ultimo_erro = None

    for device, bloco, exclusivo in configuracoes:

        stream = None

        try:

            extra = None

            if exclusivo:

                extra = sd.WasapiSettings(

                    exclusive=True

                )

            stream = sd.OutputStream(

                device=device,

                samplerate=SAMPLE_RATE,

                channels=2,

                blocksize=bloco,

                dtype="float32",

                latency="low",

                extra_settings=extra,

                callback=audio_callback

            )

            stream.start()

            return stream, bloco, exclusivo

        except (

            sd.PortAudioError,

            ValueError,

            AttributeError

        ) as erro:

            ultimo_erro = erro

            if stream is not None:

                stream.close()

    raise RuntimeError(

        f"Erro ao iniciar audio: {ultimo_erro}"

    )
