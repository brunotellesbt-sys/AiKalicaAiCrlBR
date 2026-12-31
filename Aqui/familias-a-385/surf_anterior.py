"""Repetir os mesmos comandos nas ROMs de #396, indicadas por --roms."""
from capturas import CASES, capture, main

if __name__ == "__main__":
    previous = {}
    for name, target in (("rota-111", 194), ("labirinto", 222)):
        place, x, y, _, delay = CASES[name]
        previous[name] = place, x, y, target, delay
    main(previous, capture, __doc__)
