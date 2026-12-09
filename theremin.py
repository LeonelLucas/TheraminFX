from app import state
from core.pitch import MotorContinuo
from effects.engine import MotorEfeitos
from studio.recorder import GravadorWav
from studio.spectrum import EspectroAudio
from ui.main_window import main

if __name__ == "__main__":
    state.motor_continuo = MotorContinuo()
    state.motor_efeitos = MotorEfeitos()
    state.gravador = GravadorWav()
    state.espectro_audio = EspectroAudio()
    main()
