"""Repetir as dez comparações de evolução em #396, indicado por --roms."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "estabilidade-c/condicoes"))
from jogar_condicoes import main, play
from familias_385 import BASE

if __name__ == "__main__":
    main(BASE, play, __doc__)
