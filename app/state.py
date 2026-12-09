from config.settings import *
from config.scales import gerar_escala
from config.instruments import CAMADAS, PRESETS
import threading
import queue
import json
import math

ESCALA_ATUAL = gerar_escala("A", "Menor", "Pentatônica")
ESCALA_PROCESSADA = ESCALA_ATUAL
nota_display = None

PRESET_ATUAL = "Cathedral Organ"
SFID = None

# Pre-calculo das vozes

VOZES = tuple(

    (
        canal,
        NOTA_BASE + transposicao,
        detune / 100.0
    )

    for canal, _, transposicao, _, _, detune
    in CAMADAS

)

estado_sensor = (
    27.5, 0.0, 0.0, False
)

encerrar = threading.Event()
eventos_botoes = queue.SimpleQueue()
indicacao_display = (None, 0.0)

indice_atual = -1

falhas_audio = 0
intervalo_sensor = 0.0

erro_serial = None
erro_audio = None

synth = None

FX_FACTORY = dict(reverb=.95, room=1., damp=.28, chorus=.35,
                  speed=.30, depth=5., delay=.34, feedback=.52,
                  time=.420, drive=0., volume=.85)
FX_LIMITS = dict(reverb=(0,1), room=(0,1), damp=(0,1), chorus=(0,1),
                 speed=(.1,5), depth=(0,20), delay=(0,1), feedback=(0,.85),
                 time=(.09,1.5), drive=(0,1), volume=(0,1))
FX_PATH = BASE_DIR / "data" / "groovy_fx.json"
def fx_validar(d):
    r = FX_FACTORY.copy()
    for k,(lo,hi) in FX_LIMITS.items():
        try:
            v = float(d[k])
            if math.isfinite(v): r[k] = max(lo,min(hi,v))
        except (KeyError, TypeError, ValueError): pass
    return r
fx_banco = {n: FX_FACTORY.copy() for n in PRESETS}
fx_presets = {}
try:
    dados = json.loads(FX_PATH.read_text(encoding="utf-8"))
    for n in fx_banco: fx_banco[n] = fx_validar(dados.get("instrumentos",{}).get(n,{}))
    fx_presets = {n:fx_validar(v) for n,v in dados.get("presets",{}).items() if isinstance(v,dict)}
except (OSError, ValueError, TypeError, AttributeError): pass
fx_alvo = fx_banco[PRESET_ATUAL].copy()
fx_synth_aplicado = None

def fx_salvar():
    tmp = FX_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(dict(instrumentos=fx_banco,presets=fx_presets),ensure_ascii=False,indent=2),encoding="utf-8")
    tmp.replace(FX_PATH)

player_wav = None

motor_continuo = None
motor_efeitos = None
gravador = None
espectro_audio = None


