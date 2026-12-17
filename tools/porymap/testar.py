"""Teste da API do próprio Porymap em uma pasta descartável."""

import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from projeto import GRID, HERE, demo


def execute(binary, root, folder, marker):
    env = dict(
        os.environ,
        XDG_DATA_HOME=str(root / "data"),
        XDG_CONFIG_HOME=str(root / "config"),
        QT_QPA_PLATFORM="offscreen",
    )
    output = root / "log"
    with output.open("wb") as log:
        proc = subprocess.Popen([binary, folder], env=env, stdout=log, stderr=log)
        try:
            for _ in range(200):
                time.sleep(0.1)
                text = output.read_text(errors="replace")
                if proc.poll() is not None or marker in text:
                    break
            if "Porymap v6.3.1" not in text or marker not in text or "ERROR" in text:
                raise RuntimeError(text)
        finally:
            if proc.poll() is None:
                proc.terminate()
                proc.wait(timeout=5)


def check(binary):
    with tempfile.TemporaryDirectory(prefix="pory-teste-") as name:
        root = Path(name)
        folder = root / "oficina"
        demo(folder)
        before = (folder / GRID).read_bytes()
        shutil.copyfile(HERE / "conferir.js", folder / "conferir.js")
        with (folder / "porymap.user.cfg").open("a") as f:
            f.write("custom_scripts=conferir.js:1\n")
        execute(binary, root, folder, "OFICINA_OK 12x10")
        if before != (folder / GRID).read_bytes():
            raise RuntimeError("O ensaio alterou a grade de origem")
    print("Porymap 6.3.1 · Oficina 12×10 · bloco, colisão, altura e restauração OK")


if __name__ == "__main__":
    check(sys.argv[1] if len(sys.argv) > 1 else "porymap")
