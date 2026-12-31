"""Corrigir exclusivamente a lista de destinos de AREA nas edições Gen 1–4."""

from hashlib import sha256
from pathlib import Path
from runpy import run_path
from struct import Struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-fosseis-hisui/manifest.json"
transform = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))["transform"]
encode = run_path(str(HERE.parent / "gen1-4-dialogos-ingles/montar.py"))["encode"]

AREA = slice(0x90495C, 0x9098B4)
POINT = Struct("<HHBBBB")
HINT = slice(0x411E55, 0x411E7B)
TEXT = "Route 103 or evolve Surskit Lv. 22."
# IDs compactados (grupo << 8 | número). Não desativar outras espécies desses mapas.
OMIT = {
    # Masquerain não entra no sorteio de água de Surskit. Manter a grama da Route 103.
    **{m: (284,) for m in (32, 34, 35, 36, 0x2506, 0x2518, 0x2537, 0x2539)},
    # Tabela de famílias terrestres, mas sem cabeçalho terrestre nem piso de encontro.
    0x2304: (125, 239, 325, 326, 466),
    0x250C: (16, 17, 18, 43, 44, 45, 114, 182, 357, 465),
    0x250F: (16, 17, 18, 165, 166, 401, 402, 412, 413, 414),
    0x253D: (74, 75, 76, 177, 178, 374, 375, 376, 436, 437),
    # Água isolada do cais, rota sem água, trecho marítimo sem grama.
    0x2400: (116, 117, 230),
    0x253B: (72, 73, 129, 130, 278, 279, 456, 457),
    0x5C3F: (418, 419),
}


def install(data, edition):
    return transform(data, edition, False, HERE)


def parent(data, edition):
    return transform(data, edition, True, HERE)


def patch(data):
    if (
        sha256(data[AREA]).hexdigest()
        != "8729af9e24e30b7f1fb1f1ed6a586d98abda0be0f0b480814233a322c5daab57"
    ):
        raise ValueError("A lista de AREA mudou desde o #398")
    out = bytearray(data)
    pending = {(m, n) for m, species in OMIT.items() for n in species}
    remaining = set()
    for i, (n, m, x, y, fixed, cap) in enumerate(POINT.iter_unpack(data[AREA])):
        if (m, n) not in pending:
            if cap in (0, 4) and not fixed:
                remaining.add(n)
            continue
        if fixed or cap != 4:
            raise ValueError(("Marcador protegido", n, m))
        # Reverter ao filtro de slot inativo usado antes de gen1-4-encontros.
        # O leitor percorre a tabela inteira, inclusive ao mudar de página.
        out[AREA.start + POINT.size * i + 7] = 9
        pending.remove((m, n))
    if pending or any(n not in remaining for group in OMIT.values() for n in group):
        raise ValueError("Marcador ausente ou espécie sem outra indicação")
    size = HINT.stop - HINT.start
    if (
        data[HINT] != encode("Celadon: Evolve Surskit at Lv. 22.").ljust(size, b"\xff")
        or len(encode(TEXT)) >= size
    ):
        raise ValueError("Conferir a caixa de texto de Masquerain")
    out[HINT] = encode(TEXT).ljust(size, b"\xff")
    return bytes(out)


if __name__ == "__main__":
    build = run_path(str(ROOT / "tools/hoenn/build_gen1_4_reversible.py"))["build_pair"]
    build(Path(sys.argv[1]), Path(sys.argv[2]), BASE, patch, {})
