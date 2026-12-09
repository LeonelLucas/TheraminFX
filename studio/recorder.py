from app import state
from config.settings import *
import threading
import queue
import wave
import numpy as np
from datetime import datetime


class GravadorWav:
    def __init__(self):
        self.lock = threading.Lock()
        self.fila = None
        self.worker = None
        self.resultados = queue.SimpleQueue()
        self.perdas = 0

    def iniciar(self):
        pasta = BASE_DIR / "gravacoes"
        pasta.mkdir(exist_ok=True)
        caminho = pasta / datetime.now().strftime("Theremin_%Y%m%d_%H%M%S_%f.wav")
        fila = queue.Queue(maxsize=2048)
        arquivo = wave.open(str(caminho), "wb")
        arquivo.setnchannels(2)
        arquivo.setsampwidth(2)
        arquivo.setframerate(SAMPLE_RATE)
        self.perdas = 0
        def escrever():
            erro = None
            try:
                with arquivo:
                    while True:
                        bloco = fila.get()
                        if bloco is None:
                            break
                        if erro is None:
                            try:
                                pcm = np.rint(np.clip(bloco, -1, 1) * 32767).astype("<i2")
                                arquivo.writeframesraw(pcm.tobytes())
                            except Exception as exc:
                                erro = str(exc)
            except Exception as exc:
                erro = str(exc)
            self.resultados.put((caminho, erro, self.perdas))
        self.worker = threading.Thread(target=escrever, daemon=False)
        self.worker.start()
        with self.lock:
            self.fila = fila

    def capturar(self, audio):
        if self.fila is None:
            return
        if not self.lock.acquire(False):
            return
        try:
            if self.fila is not None:
                try:
                    self.fila.put_nowait(audio.copy())
                except queue.Full:
                    self.perdas += len(audio)
        finally:
            self.lock.release()

    def parar(self):
        with self.lock:
            fila, self.fila = self.fila, None
        if fila is not None:
            # Finalizacao em outra thread, inclusive se a fila estiver cheia.
            threading.Thread(target=fila.put, args=(None,), daemon=False).start()

    def aguardar(self):
        self.parar()
        if self.worker is not None:
            self.worker.join()
