"""Retirar a evolução por local de Eevee e a por beleza de Feebas na Gen 1–4."""
from pathlib import Path
from runpy import run_path
from struct import pack, unpack_from
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-duplas-galactic/manifest.json"
transform = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))["transform"]
END = pack("<HHHxxI", 0xFFFF, 0, 0, 0)


def install(data, edition):
    return transform(data, edition, False, HERE)


def parent(data, edition):
    return transform(data, edition, True, HERE)


def table(data, species, size):
    addr, = unpack_from("<I", data, 0xAAF110 + 260 * species + 160)
    pos = addr - 0x08000000
    if pos < 0 or data.count(pack("<I", addr)) != 1 or not data.startswith(END, pos + 12 * size):
        raise ValueError(f"Tabela de evolução divergente ou compartilhada para {species}")
    return pos, [data[i:i+12] for i in range(pos, pos + size * 12, 12)]


def patch(data):
    out = bytearray(data)
    eevee, rows = table(data, 133, 10)
    if [unpack_from("<HHH", row) for row in rows[6:]] != [
        (1, 0, 470), (3, 214, 470), (1, 0, 471), (3, 215, 471)
    ]:
        raise ValueError("Métodos de Eevee divergentes")
    # Preservar as outras entradas, inclusive as duas de amizade e horário.
    out[eevee + 6*12:eevee + 10*12] = rows[7] + rows[9] + END * 2
    feebas, rows = table(data, 349, 2)
    if [unpack_from("<HHH", row) for row in rows] != [(1, 0, 350), (1, 30, 350)]:
        raise ValueError("Métodos de Feebas divergentes")
    condition, = unpack_from("<I", rows[1], 8)
    if unpack_from("<HHI", data, condition - 0x08000000) != (7, 234, 0):
        raise ValueError("Prism Scale não encontrada")
    out[feebas:feebas + 24] = rows[1] + END
    return bytes(out)


if __name__ == "__main__":
    build = run_path(str(ROOT / "tools/hoenn/build_gen1_4_reversible.py"))["build_pair"]
    build(Path(sys.argv[1]), Path(sys.argv[2]), BASE, patch, {})
