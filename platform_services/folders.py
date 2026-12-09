import os
import sys
import subprocess
from pathlib import Path


def abrir_pasta(pasta):
    pasta = Path(pasta).resolve()
    pasta.mkdir(parents=True, exist_ok=True)

    if os.getenv("THEREMIN_DOCKER") == "1":
        (pasta / ".open_folder").touch()

    elif os.name == "nt":
        os.startfile(str(pasta))

    elif sys.platform == "darwin":
        subprocess.Popen(["open", str(pasta)])

    else:
        subprocess.Popen(["xdg-open", str(pasta)])
