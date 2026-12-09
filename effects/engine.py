from app import state
from config.settings import *
import math
import numpy as np
from app.state import FX_FACTORY


def fx_atualizar_synth():
    # Estado compartilhado em app.state
    alvo = state.fx_alvo
    if alvo is state.fx_synth_aplicado: return
    anterior = state.fx_synth_aplicado or FX_FACTORY
    for k,metodo in (("reverb","set_reverb_level"),("room","set_reverb_roomsize"),
                     ("damp","set_reverb_damp"),("chorus","set_chorus_level"),
                     ("speed","set_chorus_speed"),("depth","set_chorus_depth")):
        if alvo[k] != anterior[k]:
            fn = getattr(state.synth,metodo,None)
            if callable(fn): fn(alvo[k])
    state.fx_synth_aplicado = alvo

class MotorEfeitos:

    def __init__(self):

        self.delay_size = int(SAMPLE_RATE * 1.5) + MAX_FRAMES
        self.fx = FX_FACTORY.copy()

        if self.delay_size < MAX_FRAMES:

            raise ValueError(
                "Delay menor que MAX_FRAMES."
            )

        self.delay = np.zeros(

            (self.delay_size, 2),

            dtype=np.float32

        )

        self.pos = 0

        self.audio = np.empty(

            (MAX_FRAMES, 2),

            dtype=np.float32

        )

        self.eco = np.empty_like(self.audio)
        self.temp = np.empty_like(self.audio)

        self.mid = np.empty(

            MAX_FRAMES,

            dtype=np.float32

        )

        self.side = np.empty_like(self.mid)

        self.ganho = 1.0

        self.normalizacao = (
            VOLUME / 32768.0
        )

        self.width = (
            STEREO_WIDTH * 0.5
        )

        self.inv_limiter = (
            1.0 / LIMITER
        )

    def processar(self, samples, frames):

        alvo = state.fx_alvo
        coef = -math.expm1(-frames / (SAMPLE_RATE * .025))
        for k in ("volume","drive","delay","feedback","time"):
            self.fx[k] += (alvo[k]-self.fx[k])*coef
        audio = self.audio[:frames]
        eco = self.eco[:frames]
        temp = self.temp[:frames]

        mid = self.mid[:frames]
        side = self.side[:frames]

        # ==================================
        # CONVERSAO DE AUDIO
        # ==================================

        np.multiply(

            samples.reshape(frames, 2),

            self.fx["volume"] / 32768.0,

            out=audio,

            casting="unsafe"

        )

        # ==================================
        # DELAY CIRCULAR
        # ==================================

        pos = self.pos
        atraso = max(MAX_FRAMES, int(SAMPLE_RATE*self.fx["time"]))
        leitura = (pos-atraso) % self.delay_size
        n = min(frames,self.delay_size-leitura)
        eco[:n] = self.delay[leitura:leitura+n]
        if n < frames: eco[n:] = self.delay[:frames-n]
        np.multiply(eco[:,::-1],self.fx["feedback"],out=temp)
        np.add(audio,temp,out=temp)
        n = min(frames,self.delay_size-pos)
        self.delay[pos:pos+n] = temp[:n]
        if n < frames: self.delay[:frames-n] = temp[n:]
        self.pos = (pos+frames)%self.delay_size
        np.multiply(eco,self.fx["delay"],out=temp)
        audio += temp
        drive = self.fx["drive"]
        if drive > .0001:
            np.multiply(audio,1+12*drive,out=temp)
            np.tanh(temp,out=temp)
            audio *= 1-drive
            audio += temp*drive

        # ==================================
        # EXPANSAO ESTEREO
        # ==================================

        np.add(

            audio[:, 0],

            audio[:, 1],

            out=mid

        )

        mid *= 0.5

        np.subtract(

            audio[:, 0],

            audio[:, 1],

            out=side

        )

        side *= self.width

        np.add(

            mid,

            side,

            out=audio[:, 0]

        )

        np.subtract(

            mid,

            side,

            out=audio[:, 1]

        )

        # ==================================
        # COMPRESSAO ESTEREO
        # ==================================

        np.abs(audio, out=temp)

        pico = float(temp.max())

        ganho_alvo = 1.0

        if pico > COMPRESSOR_THRESHOLD:

            amplitude_alvo = (

                COMPRESSOR_THRESHOLD

                + (
                    pico - COMPRESSOR_THRESHOLD
                ) / COMPRESSOR_RATIO

            )

            ganho_alvo = (
                amplitude_alvo / pico
            )

        constante = (

            COMPRESSOR_ATTACK

            if ganho_alvo < self.ganho

            else COMPRESSOR_RELEASE

        )

        coeficiente = -math.expm1(

            -frames / (
                SAMPLE_RATE * constante
            )

        )

        self.ganho += (

            ganho_alvo - self.ganho

        ) * coeficiente

        audio *= self.ganho

        # ==================================
        # LIMITADOR SUAVE
        # ==================================

        audio *= self.inv_limiter

        np.tanh(audio, out=audio)

        audio *= LIMITER

        return audio
