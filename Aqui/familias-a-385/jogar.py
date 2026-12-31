"""Usar os itens pelo menu e comparar a equipe antes e após SAVE e Continue."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "estabilidade-c/condicoes"))
from jogar_condicoes import main, play
from familias_385 import CASES

if __name__ == "__main__":
    main(CASES, play, __doc__)
