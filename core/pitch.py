from app import state
from config.settings import *
import math
from core.filters import limitar


class MotorContinuo:

    def __init__(self):

        self.ativo = False

        self.pitch_atual = float(NOTA_BASE)
        self.pitch_alvo = float(NOTA_BASE)

        self.envelope = 0.0

        self.ultimo_ativo = 0.0

        self.ultimo_bend = [-99999] * len(state.VOZES)

        self.ultima_expressao = -1

    # --------------------------------------
    # ATUALIZACAO DA AFINACAO
    # --------------------------------------

    def aplicar_pitch(self):

        deslocamento = (
            self.pitch_atual - NOTA_BASE
        )

        for i, (canal, nota, detune) in enumerate(state.VOZES):

            bend = int(round(

                (deslocamento + detune)
                * PITCH_FACTOR

            ))

            bend = limitar(
                bend,
                -8192,
                8191
            )

            # Evita chamadas MIDI redundantes

            if bend != self.ultimo_bend[i]:

                state.synth.pitch_bend(
                    canal,
                    bend
                )

                self.ultimo_bend[i] = bend

    # --------------------------------------
    # CONTROLE SUAVE DE VOLUME
    # --------------------------------------

    def aplicar_expressao(self):

        expressao = int(round(
            self.envelope * 127
        ))

        expressao = limitar(
            expressao,
            0,
            127
        )

        if expressao != self.ultima_expressao:

            for canal, _, _ in state.VOZES:

                state.synth.cc(
                    canal,
                    11,
                    expressao
                )

            self.ultima_expressao = expressao

    # --------------------------------------
    # INICIALIZACAO DAS VOZES
    # --------------------------------------

    def iniciar(self, nota, agora):

        self.pitch_atual = float(nota)
        self.pitch_alvo = float(nota)

        self.envelope = 0.0

        self.ultimo_ativo = agora

        self.aplicar_pitch()
        self.aplicar_expressao()

        # Noteon executado apenas quando
        # iniciamos uma nova frase musical.

        for canal, nota_base, _ in state.VOZES:

            state.synth.noteon(
                canal,
                nota_base,
                100
            )

        self.ativo = True

    # --------------------------------------
    # DESLIGAMENTO DAS VOZES
    # --------------------------------------

    def desligar(self):

        for canal, nota_base, _ in state.VOZES:

            state.synth.noteoff(
                canal,
                nota_base
            )

        self.ativo = False

        self.envelope = 0.0

    # --------------------------------------
    # PORTAMENTO ADAPTATIVO
    # --------------------------------------

    def obter_portamento(self, velocidade):

        if not PORTAMENTO_ADAPTATIVO:

            return PORTAMENTO_MAX

        movimento = limitar(

            abs(velocidade) / VELOCIDADE_MAX,

            0.0,
            1.0

        )

        return (

            PORTAMENTO_MAX

            - movimento * (
                PORTAMENTO_MAX
                - PORTAMENTO_MIN
            )

        )

    # --------------------------------------
    # PROCESSAMENTO POR BLOCO
    # --------------------------------------

    def atualizar(
        self,
        nota,
        velocidade,
        presente,
        frames,
        agora
    ):

        dt = frames / SAMPLE_RATE

        if presente:

            self.ultimo_ativo = agora

            if not self.ativo:

                self.iniciar(
                    nota,
                    agora
                )

            self.pitch_alvo = float(nota)

        if not self.ativo:
            return

        # ==================================
        # PORTAMENTO CONTINUO
        # ==================================

        portamento = self.obter_portamento(
            velocidade
        )

        coeficiente = -math.expm1(
            -dt / portamento
        )

        self.pitch_atual += (

            self.pitch_alvo
            - self.pitch_atual

        ) * coeficiente

        # Evita atualizacoes infinitesimais

        if abs(
            self.pitch_alvo - self.pitch_atual
        ) < 0.001:

            self.pitch_atual = self.pitch_alvo

        self.aplicar_pitch()

        # ==================================
        # ENVELOPE SUAVE
        # ==================================

        alvo = 1.0 if presente else 0.0

        constante = (
            FADE_IN if presente else FADE_OUT
        )

        coef_envelope = -math.expm1(
            -dt / constante
        )

        self.envelope += (

            alvo - self.envelope

        ) * coef_envelope

        if abs(alvo - self.envelope) < 0.001:

            self.envelope = alvo

        self.aplicar_expressao()

        # Mantem as vozes por um pequeno
        # periodo para evitar reataques
        # causados por perdas breves do sensor.

        if (
            not presente
            and agora - self.ultimo_ativo
            > TEMPO_REPOUSO
        ):

            self.desligar()


def obter_indice(distancia, escala):

    posicao = (

        DIST_MAX - distancia

    ) * (len(escala) / (DIST_MAX - DIST_MIN))

    anterior = state.indice_atual

    if anterior >= 0:

        if (

            anterior - HISTERESE

            <= posicao

            <= anterior + 1 + HISTERESE

        ):

            return anterior

    return limitar(

        int(posicao),

        0,

        len(escala) - 1

    )
