import numpy as np


class EspectroAudio:
    def __init__(self, tamanho=8192):
        self.buffer = np.zeros(tamanho, dtype=np.float32)
        self.pos = 0
        self.total = 0
        self.seq = 0

    def capturar(self, audio):
        n = len(audio)
        if not n:
            return
        self.seq += 1
        try:
            p = self.pos
            k = min(n, len(self.buffer)-p)
            np.add(audio[:k, 0], audio[:k, 1], out=self.buffer[p:p+k])
            self.buffer[p:p+k] *= .5
            if k < n:
                np.add(audio[k:, 0], audio[k:, 1], out=self.buffer[:n-k])
                self.buffer[:n-k] *= .5
            self.pos = (p+n) % len(self.buffer)
            self.total += n
        finally:
            self.seq += 1

    def amostra(self):
        seq = self.seq
        if seq % 2 or self.total < len(self.buffer):
            return None
        p = self.pos
        dados = np.concatenate((self.buffer[p:], self.buffer[:p]))
        return dados if seq == self.seq else None
