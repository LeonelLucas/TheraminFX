

class PlayerWav:
    def __init__(self, audio):
        self.audio = audio
        self.pos = 0
        self.pausado = False
        self.finalizado = False

    def renderizar(self, outdata):
        outdata.fill(0)
        if self.pausado or self.finalizado:
            return
        n = min(len(outdata), len(self.audio) - self.pos)
        outdata[:n] = self.audio[self.pos:self.pos+n]
        self.pos += n
        self.finalizado = self.pos >= len(self.audio)
