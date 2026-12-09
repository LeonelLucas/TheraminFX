from app import state
from config.settings import *
import os
from config.instruments import PRESETS
from core.pitch import MotorContinuo
DLL_HANDLES = []

if os.name == "nt":

    pasta_fluid = BASE_DIR / "fluidsynth"

    if pasta_fluid.exists():

        for dll in pasta_fluid.rglob("*fluidsynth*.dll"):

            pasta = str(dll.parent)

            os.environ["PATH"] = (
                pasta + os.pathsep + os.environ["PATH"]
            )

            DLL_HANDLES.append(
                os.add_dll_directory(pasta)
            )

            break

import fluidsynth


def configurar_efeitos():

    configuracoes = (

        ("set_reverb_roomsize", REVERB_ROOM),
        ("set_reverb_damp", REVERB_DAMP),
        ("set_reverb_width", REVERB_WIDTH),
        ("set_reverb_level", REVERB_LEVEL),

        ("set_chorus_nr", CHORUS_NR),
        ("set_chorus_level", CHORUS_LEVEL),
        ("set_chorus_speed", CHORUS_SPEED),
        ("set_chorus_depth", CHORUS_DEPTH)

    )

    for metodo, valor in configuracoes:

        funcao = getattr(

            state.synth,

            metodo,

            None

        )

        if callable(funcao):

            try:

                funcao(valor)

            except Exception as erro:

                print(
                    f"Aviso: {metodo}: {erro}"
                )

        else:

            print(
                f"Aviso: {metodo} indisponivel."
            )


# ==========================================
# CONFIGURACAO DAS CAMADAS
# ==========================================

def configurar_camadas(sfid):

    for camada in state.CAMADAS:

        (
            canal,
            instrumento,
            transposicao,
            volume,
            pan,
            detune
        ) = camada

        resultado = state.synth.program_select(

            canal,

            sfid,

            0,

            instrumento

        )

        if resultado != 0:

            raise RuntimeError(
                f"Erro no canal {canal}"
            )

        # Volume individual

        state.synth.cc(canal, 7, volume)

        # Distribuicao estereo

        state.synth.cc(canal, 10, pan)

        # Expressao inicial silenciosa

        state.synth.cc(canal, 11, 0)

        # Reverb e chorus

        state.synth.cc(canal, 91, 120)
        state.synth.cc(canal, 93, 22 if canal < 7 else 65)

        # ==================================
        # AMPLIA A FAIXA DO PITCH BEND
        # ==================================

        if hasattr(state.synth, "pitch_wheel_sens"):

            state.synth.pitch_wheel_sens(

                canal,

                PITCH_RANGE

            )

        else:

            # Configuracao MIDI RPN alternativa

            state.synth.cc(canal, 101, 0)
            state.synth.cc(canal, 100, 0)

            state.synth.cc(canal, 6, PITCH_RANGE)
            state.synth.cc(canal, 38, 0)

            state.synth.cc(canal, 101, 127)
            state.synth.cc(canal, 100, 127)

        state.synth.pitch_bend(canal, 0)

        print(

            f"Canal {canal}"

            f" | MIDI {instrumento:3d}"

            f" | Volume {volume:3d}"

            f" | Pan {pan:3d}"

            f" | Detune {detune:+d}"

        )


# ==========================================
# INICIALIZACAO DO SINTETIZADOR
# ==========================================

def iniciar_orgao():

    # Estado compartilhado em app.state

    if not os.path.isfile(SOUNDFONT):

        raise FileNotFoundError(

            f"SoundFont nao encontrado: {SOUNDFONT}"

        )

    state.synth = fluidsynth.Synth(

        gain=SYNTH_GAIN,

        samplerate=float(SAMPLE_RATE)

    )

    sfid = state.synth.sfload(SOUNDFONT)

    if sfid < 0:

        raise RuntimeError(
            "Erro ao carregar SoundFont."
        )

    state.SFID = sfid
    configurar_efeitos()

    configurar_camadas(sfid)

    # Aquecimento inicial

    state.synth.get_samples(BLOCK_SIZE * 4)


def aplicar_preset(nome):
    # Executado apenas com o stream parado; efeitos V5 intactos.
    # Estado compartilhado em app.state
    for canal, *_ in state.CAMADAS:
        state.synth.cc(canal, 120, 0)
    state.CAMADAS = PRESETS[nome]
    state.VOZES = tuple((c, NOTA_BASE+t, d/100.0) for c, _, t, _, _, d in state.CAMADAS)
    configurar_camadas(state.SFID)
    state.motor_continuo = MotorContinuo()
    state.PRESET_ATUAL = nome
    state.fx_alvo = state.fx_banco[nome].copy()
