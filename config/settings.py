import os
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parents[1]


PORTA = os.getenv("THEREMIN_SERIAL", "COM3")
BAUD_RATE = 9600

SAMPLE_RATE = 48000
BLOCK_SIZE = 64
MAX_FRAMES = 4096

WASAPI_EXCLUSIVO = True

DIST_MIN = 5.0
DIST_MAX = 50.0

VOLUME = 0.85
SYNTH_GAIN = 0.16

SOUNDFONT = str(BASE_DIR / "piano.sf2")


NOTA_BASE = 69

PITCH_RANGE = 24

PITCH_FACTOR = 8192.0 / PITCH_RANGE

PORTAMENTO_MIN = 0.012
PORTAMENTO_MAX = 0.035

PORTAMENTO_ADAPTATIVO = True

# Entrada e saida suaves

FADE_IN = 0.008
FADE_OUT = 0.100

# Tempo antes de desligar as vozes
# apos retirar a mao.

TEMPO_REPOUSO = 0.60


REVERB_ROOM = 1.0
REVERB_DAMP = 0.28
REVERB_WIDTH = 100.0
REVERB_LEVEL = 0.95

# ==========================================
# CHORUS
# ==========================================

CHORUS_NR = 3
CHORUS_LEVEL = 0.35
CHORUS_SPEED = 0.30
CHORUS_DEPTH = 5.0

# ==========================================
# DELAY ESTEREO
# ==========================================

DELAY_TIME = 0.420
DELAY_FEEDBACK = 0.52
DELAY_MIX = 0.34

# ==========================================
# ESPACIALIDADE E DINAMICA
# ==========================================

STEREO_WIDTH = 1.50

COMPRESSOR_THRESHOLD = 0.35
COMPRESSOR_RATIO = 2.5

COMPRESSOR_ATTACK = 0.005
COMPRESSOR_RELEASE = 0.080

LIMITER = 0.95

# ==========================================
# FILTRO PREDITIVO
# ==========================================

ALPHA = 0.95
BETA = 0.18

PREDICAO_MAX = 0.035
VELOCIDADE_MAX = 180.0

HISTERESE = 0.18

TIMEOUT_SENSOR = 0.30

