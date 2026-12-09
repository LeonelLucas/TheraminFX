from app import state
from config.settings import *


def limitar(valor, minimo, maximo):

    if valor < minimo:
        return minimo

    if valor > maximo:
        return maximo

    return valor


# ==========================================
# FILTRO ALPHA-BETA
# ==========================================

class FiltroAlphaBeta:

    __slots__ = (
        "posicao",
        "velocidade",
        "tempo"
    )

    def __init__(self):
        self.reset()

    def reset(self):

        self.posicao = None
        self.velocidade = 0.0
        self.tempo = 0.0

    def atualizar(self, medida, agora):

        dt = agora - self.tempo

        if (
            self.posicao is None
            or dt > TIMEOUT_SENSOR
        ):

            self.posicao = medida
            self.velocidade = 0.0
            self.tempo = agora

            return medida, 0.0

        dt = limitar(dt, 0.001, 0.30)

        prevista = (
            self.posicao
            + self.velocidade * dt
        )

        erro = medida - prevista

        self.posicao = limitar(
            prevista + ALPHA * erro,
            DIST_MIN,
            DIST_MAX
        )

        self.velocidade = limitar(
            self.velocidade + BETA * erro / dt,
            -VELOCIDADE_MAX,
            VELOCIDADE_MAX
        )

        self.tempo = agora

        return self.posicao, self.velocidade
