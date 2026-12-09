from app import state
from config.settings import *
import time
import re
from config.scales import CLASSES
from core.filters import FiltroAlphaBeta


PADRAO = re.compile(
    rb"^Distancia:\s*(-?\d+(?:[.,]\d+)?)"
)


def indicar_display(comando, permanente=False):
    # Estado compartilhado em app.state
    state.indicacao_display = (comando, float("inf") if permanente else time.perf_counter() + 1.5)

def codigo_nota(nome):
    return nome[0].lower() if "#" in nome else nome[0]


def leitura_serial(arduino):

    # Estado compartilhado em app.state
    # Estado compartilhado em app.state
    # Estado compartilhado em app.state

    filtro = FiltroAlphaBeta()

    buffer = bytearray()

    ultimo_tempo = 0.0
    ultima_letra = None

    try:

        while not state.encerrar.is_set():

            # Display acompanha a nota alvo, sem I/O no callback.
            nota = state.nota_display
            comando, validade = state.indicacao_display
            if comando is not None and time.perf_counter() < validade:
                letra = comando
            else:
                letra = "-" if nota is None else codigo_nota(CLASSES[nota % 12])
            if letra != ultima_letra:
                arduino.write(letra.encode("ascii"))
                ultima_letra = letra

            disponivel = arduino.in_waiting

            dados = arduino.read(

                disponivel if disponivel else 1

            )

            if not dados:
                continue

            buffer.extend(dados)

            fim = buffer.rfind(b"\n")

            if fim < 0:

                if len(buffer) > 4096:
                    buffer.clear()

                continue

            linhas = bytes(buffer[:fim + 1]).splitlines()
            del buffer[:fim + 1]
            linha = None
            for mensagem in linhas:
                mensagem = mensagem.strip()
                if mensagem == b"LONG:12":
                    state.eventos_botoes.put(112)
                elif mensagem == b"LONG:16":
                    state.eventos_botoes.put(116)
                elif mensagem.startswith(b"BTN:"):
                    try:
                        botao = int(mensagem[4:])
                        if 1 <= botao <= 16:
                            state.eventos_botoes.put(botao)
                    except ValueError:
                        pass
                elif PADRAO.match(mensagem) or mensagem == b"Sem resposta":
                    linha = mensagem
            if linha is None:
                continue

            agora = time.perf_counter()

            resultado = PADRAO.search(linha)

            if resultado is None:

                state.estado_sensor = (

                    0.0,

                    0.0,

                    agora,

                    False

                )

                filtro.reset()

                continue

            distancia = float(

                resultado.group(1).replace(

                    b",",

                    b"."

                )

            )

            if ultimo_tempo > 0:

                dt = agora - ultimo_tempo

                if state.intervalo_sensor == 0:

                    state.intervalo_sensor = dt

                else:

                    state.intervalo_sensor = (

                        0.90 * state.intervalo_sensor

                        + 0.10 * dt

                    )

            ultimo_tempo = agora

            if not DIST_MIN <= distancia <= DIST_MAX:

                state.estado_sensor = (

                    distancia,

                    0.0,

                    agora,

                    False

                )

                filtro.reset()

                continue

            posicao, velocidade = (

                filtro.atualizar(

                    distancia,

                    agora

                )

            )

            state.estado_sensor = (

                posicao,

                velocidade,

                agora,

                True

            )

    except Exception as erro:

        state.erro_serial = str(erro)

        state.encerrar.set()
