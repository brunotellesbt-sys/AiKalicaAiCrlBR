"""Completar a vista da costa só onde a câmera já saiu dos mapas."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack, unpack_from
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools" / name) for name in ("porymap", "hoenn")]
from campanha import Campaign

common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
BASE = HERE.parent / "gen1-4-mata-dewford/manifest.json"
START, END = 0x46E8C0, 0x46F000
CALLS = ((0x15170A, 0x477C00, START), (0x151786, 0x51FE24, START + 8))


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


# Faixas inclusivas (x inicial, x final, y inicial, y final, arte).
# Arte em ordem de leitura 2x2, ancorada na primeira célula da faixa.
# Em todo recorte, as primeiras faixas têm prioridade sobre o fundo.
TREES = (0x1D4, 0x1D5, 0x1DC, 0x1DD)
LEAVES = (0x14, 0x15, 0x1C, 0x1D)
BUSH = 0xC7
STONE = 0x71
BANDS = {
    # Orla entre a água e a mata a oeste de Rustboro.
    (0, 3): [
        (-1, -1, 0, 32, 0x190),
        (-1, -1, 33, 33, 0x198),
    ],
    # Canais de Hoenn com fundo de árvores.
    (0, 18): [
        (26, 26, -8, -1, 0x190),
        (27, 36, -1, -1, 0x1F9),
        (27, 36, -8, -2, 0x170),
        (37, 37, -8, -1, 0x192),
        (38, 38, -8, -1, 0x73),
        (39, 45, -8, -1, STONE),
        (46, 46, -8, -1, 0x75),
        (26, 26, 22, 29, 0x190),
        (27, 42, 22, 22, 0x1F9),
        (27, 42, 23, 29, 0x170),
        (43, 43, 22, 29, 0x192),
        (44, 79, 22, 29, BUSH),
    ],
    (0, 36): [
        (0, 0, 20, 27, 0x70),
        (1, 5, 20, 27, STONE),
        (6, 6, 20, 27, 0x75),
        (7, 7, 20, 27, 0x190),
        (8, 19, 20, 20, 0x1F9),
        (8, 19, 21, 27, 0x170),
        (60, 80, 20, 20, 0x1F9),
        (60, 80, 21, 27, 0x170),
        (81, 81, 20, 20, 0x192),
        (81, 81, 21, 21, 0x19A),
        (81, 81, 22, 27, 0x170),
        (82, 82, 20, 20, 0x7B),
        (82, 82, 21, 21, 0x181),
        (82, 82, 22, 25, 0x192),
        (82, 82, 26, 26, 0x19A),
        (82, 82, 27, 27, 0x170),
        (83, 83, 20, 20, 0x89),
        (83, 83, 21, 25, 0x73),
        (83, 87, 26, 26, 0x189),
        (83, 87, 27, 27, 0x170),
    ],
    (0, 38): [
        (95, 95, -8, -1, 0x190),
        (96, 99, -1, -1, 0x1F9),
        (96, 99, -8, -2, 0x170),
        (140, 147, -8, 5, 0x170),
        (140, 147, 6, 6, 0x193),
    ],
    # Lilycove. Continuar as duas laterais do terraço e fechar o telhado.
    (0, 5): [
        (-8, -1, -8, 9, TREES),
        (0, 0, -8, -1, 0x70),
        (1, 1, -8, -1, 0x73),
        (2, 3, -8, -1, TREES),
        (4, 7, -7, -1, TREES),
        (8, 8, -8, -2, BUSH),
        (8, 8, -1, -1, 0x16),
        (9, 14, -1, -1, (0x1E4, 0x1E5)),
        (9, 14, -8, -2, TREES),
        (15, 18, -7, -1, TREES),
        (19, 22, -7, -1, TREES),
        (23, 23, -1, -1, 0x2F8),
        (24, 30, -1, -1, 0x2F9),
        (31, 31, -1, -1, 0x2FA),
        (23, 31, -8, -2, BUSH),
        (32, 33, -7, -1, TREES),
        (34, 35, -8, -1, TREES),
        (36, 38, -8, -1, 0x75),
        (39, 39, -8, -1, 0x190),
        (66, 66, -1, -1, 0x172),
        (67, 73, -1, -1, 0x17B),
        (74, 74, -1, -1, 0x174),
    ],
    # Ever Grande. A encosta desce até a orla, deixando o mar aberto.
    (0, 8): [
        (-1, -1, -8, 50, 0x17A),
        (0, 6, -8, -1, 0x73),
        (30, 30, -8, -1, 0x75),
        (32, 37, -8, -1, 0x75),
        (38, 38, -8, -1, BUSH),
        (39, 39, -8, -1, 0x75),
        (7, 39, -8, -1, STONE),
        (40, 40, -8, 53, 0x17C),
    ],
    # Oeste da Rota 110 e de Slateport, junto à quina da orla.
    (0, 25): [(-1, -1, -8, 4, 0x192), (-1, -1, 5, 5, 0x19A)],
    (0, 1): [(-1, -1, -8, 3, 0x192), (-1, -1, 4, 4, 0x19A)],
    # Rota 104. A conexão com Sea393 começa em y=27.
    (0, 19): [
        (-8, -1, 25, 25, (0x1E4, 0x1E5)),
        (-8, -1, 26, 26, 0x189),
        (-8, -1, -8, 24, TREES),
    ],
    (93, 93): [
        (23, 23, -7, -2, 0x192),
        (23, 23, -1, -1, 0x19A),
        (24, 31, -1, -1, 0x189),
        (24, 31, -2, -2, (0x1E4, 0x1E5)),
        (24, 31, -7, -3, TREES),
    ],
    # Rota 118. O canal entre as praias tem três células de água.
    (0, 33): [
        (-8, 5, -8, -1, BUSH),
        (6, 6, -8, -1, 0x70),
        (7, 8, -8, -1, 0x73),
        (9, 10, -8, -1, STONE),
        (11, 12, -8, -1, 0x75),
        (13, 13, -8, -1, 0x72),
        (14, 19, -8, -1, BUSH),
        (20, 20, -8, -1, 0x120),
        (21, 21, -8, -1, 0x124),
        (22, 22, -8, -1, 0x125),
        (26, 26, -8, -1, 0x123),
        (27, 28, -8, -1, 0x124),
        (29, 29, -8, -1, 0x122),
        (30, 38, -8, -1, BUSH),
        (39, 39, -8, -1, 0x70),
        (56, 56, 20, 27, 0x123),
        (57, 57, 20, 27, 0x122),
        (58, 87, 20, 27, BUSH),
    ],
    # Cristas das Rotas 131 e 132, dos dois lados de Pacifidlog.
    (0, 46): [
        (-8, 20, -8, -1, STONE),
        (21, 21, -8, -1, 0x190),
        (25, 25, -8, -1, 0x192),
        (27, 27, -8, -1, 0x73),
        (30, 31, -8, -1, 0x73),
        (33, 41, -1, -1, 0xA9),
        (42, 43, -8, -1, 0x75),
        (45, 45, -8, -1, 0x75),
        (26, 45, -8, -1, STONE),
        (46, 46, -8, -1, 0x190),
    ],
    (0, 47): [(68, 68, -8, -1, 0x17A), (69, 70, -8, -1, 0x73), (71, 87, -8, -1, STONE)],
    # Sky Pillar. Continuar a torre e fechar a areia sob a entrada.
    (24, 78): [
        (12, 12, -8, -1, 0x2A0),
        (13, 13, -8, -1, (0x2A1, 0x2A1, 0x2A2, 0x2A2)),
        (14, 14, -8, -1, 0x2A2),
        (15, 15, -8, -1, (0x2A3, 0x2A3, 0x2A2, 0x2A2)),
        (16, 16, -8, -1, 0x2A4),
        (12, 12, 23, 23, 0x19A),
        (13, 17, 23, 23, 0x12C),
        (18, 18, 23, 23, 0x198),
    ],
    (26, 9): [
        (0, 0, -8, -1, STONE),
        (1, 2, -8, -1, 0x73),
        (3, 27, -8, -1, BUSH),
        (28, 31, -8, -1, 0x75),
        (32, 32, -8, -1, 0x190),
    ],
    # Entre Cerulean e as rotas 24 e 25, acompanhar a margem da outra câmera.
    (37, 3): [
        (36, 55, -8, -1, 0x1D9),
        (48, 55, 0, 2, 0x1D9),
        (48, 55, 3, 3, (0x10A, 0x10B)),
        (48, 55, 4, 4, (0xFA, 0xFB)),
        (48, 55, 5, 9, LEAVES),
    ],
    (37, 24): [
        (-8, -1, 37, 37, (0x24, 0x25)),
        (-8, -1, 38, 38, 0x123),
        (-8, -1, 39, 39, 0x1D9),
    ],
    (37, 43): [
        (24, 31, 25, 26, 0x7C),
        (24, 31, 27, 27, 0x123),
        (24, 31, 28, 39, 0x1D9),
    ],
    # Entrada do cânion e ligação com o mar ao sul.
    (37, 60): [
        (-8, -1, 68, 68, 0x7C),
        (-8, -1, 69, 69, 0x123),
        (-8, -1, 70, 87, 0x1D9),
        (24, 31, 72, 72, 0x7C),
        (24, 31, 73, 73, 0x123),
        (24, 31, 74, 87, 0x1D9),
    ],
    # Knot Isle e a vista da mesma encosta a partir da Kindle Road.
    (37, 12): [
        (0, 0, -8, -1, 0x274),
        (1, 1, -8, -1, 0x73),
        (18, 19, -1, -1, (0x0E, 0x0F)),
        (2, 19, -8, -1, STONE),
        (20, 21, -8, -1, 0x75),
    ],
    (37, 45): [(-6, -5, 119, 119, (0x0E, 0x0F)), (-8, -5, 112, 119, STONE), (-4, -3, 112, 119, 0x75)],
    # Kin Isle e o porto. Alinhar as copas com a Bond Bridge.
    (37, 14): [
        (-8, 31, -7, -1, LEAVES),
        (-8, -1, 19, 38, LEAVES),
        (-8, -1, 39, 39, (0x24, 0x25)),
        (24, 31, -1, 22, LEAVES),
        (24, 31, 23, 23, (0x24, 0x25)),
        (24, 31, 24, 24, 0x69),
        (24, 31, 25, 25, 0x6C),
        (24, 31, 26, 39, STONE),
    ],
    (37, 49): [
        (24, 39, -8, -1, STONE),
        (40, 42, -8, -1, 0x75),
        (43, 43, -8, -1, 0x24E),
    ],
    # Bond Bridge. Seguir os troncos e as paredes nos dois lados da água.
    (37, 48): [
        (0, 25, -8, -1, LEAVES),
        (26, 26, -8, -1, 0x72),
        (27, 27, -8, -1, 0x202),
        (45, 45, -8, -1, 0x204),
        (46, 46, -8, -1, 0xA0),
        (47, 56, -7, -1, LEAVES),
        (63, 63, 20, 27, 0x204),
        (64, 64, 20, 27, 0xA0),
        (65, 84, 20, 27, LEAVES),
        (85, 85, 20, 27, 0x72),
        (86, 95, 20, 27, (0x1C, 0x1D, 0x14, 0x15)),
        (96, 101, 20, 20, 0x01),
        (96, 101, 21, 21, (0x0E, 0x0F)),
        (96, 101, 22, 27, (0x1C, 0x1D, 0x14, 0x15)),
    ],
    # Ao lado da Trainer Tower, deixar a conexão central com Quest Isle livre.
    (37, 58): [
        (47, 47, -8, -1, 0x12C),
        (48, 48, -8, -1, 0x73),
        (50, 50, -8, -1, 0x75),
        (53, 54, -1, -1, 0x7C),
        (55, 55, -8, -1, (0x2A8, 0x2A8, 0x2A0, 0x2A0)),
        (56, 60, -8, -1, (0x2A9, 0x2AA, 0x2B1, 0x2B2)),
        (61, 61, -8, -1, (0x2AE, 0x2AE, 0x2A6, 0x2A6)),
        (62, 63, -1, -1, 0x7C),
        (66, 66, -8, -1, 0x73),
        (68, 68, -8, -1, 0x75),
        (69, 69, -8, -1, 0x12A),
        (49, 67, -8, -1, STONE),
        (38, 38, 40, 43, 0x12C),
        (39, 40, 40, 42, 0x73),
        (42, 42, 40, 42, 0x73),
        (39, 47, 40, 42, STONE),
        (39, 47, 43, 43, 0x7C),
        (39, 47, 44, 44, 0x79),
        (72, 76, 40, 42, STONE),
        (77, 78, 40, 42, 0x75),
        (72, 78, 43, 43, 0x7C),
        (72, 78, 44, 44, 0x79),
        (79, 79, 40, 43, 0x12A),
    ],
    # Rotas 14, 16 e 18 de Kanto.
    (37, 32): [
        (-8, -1, 60, 67, LEAVES),
        (0, 0, 60, 60, 0x124),
        (0, 0, 61, 67, 0x12A),
        (1, 18, 60, 60, 0x123),
    ],
    (37, 33): [
        (72, 72, 20, 20, 0x124),
        (73, 79, 20, 20, 0x123),
        (72, 72, 21, 27, 0x12A),
        (73, 79, 21, 21, 0x243),
        (73, 79, 22, 27, 0x1D9),
    ],
    (37, 34): [(1, 1, -8, -1, 0x12C), (2, 47, -7, -1, LEAVES)],
    (37, 36): [(53, 53, 20, 27, 0x12C), (54, 67, 20, 27, (0x1C, 0x1D, 0x14, 0x15))],
    # Litoral de Kanto e enseada de Fuchsia.
    (76, 21): [(-1, -1, -8, -1, 0x12C), (0, 57, -8, -1, LEAVES), (58, 58, -8, -1, 0x12A)],
    (76, 27): [
        (-8, 5, -1, -1, (0x24, 0x25)),
        (-8, 5, -7, -2, LEAVES),
        (6, 35, -8, -1, LEAVES),
        (36, 36, -8, 0, 0x12A),
    ],
}


def edits():
    # Preservar os bits de altura e colisão inclusive sobre as ondas.
    return {
        (93, 93): [(31, y, 0x1170, 0x1192) for y in range(11)]
        + [(31, 11, 0x1170, 0x119A)],
        (37, 32): [
            (x, y, old + x % 2 if x != 21 or y < 58 else tip, new + x % 2 if y != 56 else new)
            for y, old, tip, new in (
                (56, 0x300E, 0, 0x3001),
                (57, 0x041E, 0, 0x040E),
                (58, 0x0414, 0x0417, 0x041E),
                (59, 0x041C, 0x041F, 0x0424),
            )
            for x in range(22)
        ],
        # No trecho estreito da enseada, uma árvore inteira ocuparia o canal.
        (90, 98): [
            (x, 9, 0x0424 + (x - 33) % 2, 0x0404 if x in (36, 45, 46, 54, 60) else 0x0405)
            for x in range(33, 63)
        ] + [(63, 9, 0x112B, 0x112A)],
    }


def table(game):
    # Diretório de layouts, seguido por faixas e blocos de arte compartilhados.
    index = bytearray()
    areas = bytearray()
    art = {}
    first = 8 * len(BANDS) + 4
    patterns = first + 6 * sum(map(len, BANDS.values()))
    for key, bands in BANDS.items():
        layout = game.layouts[game.lids[key]]
        width, height = unpack_from("<II", game.data, layout)
        index += pack("<IHH", 0x08000000 + layout, first + len(areas), len(bands) * 6)
        for x, end_x, y, end_y, pattern in bands:
            if end_x >= 0 and x < width and end_y >= 0 and y < height:
                raise ValueError(f"Faixa dentro de {key}: {x},{y}")
            if isinstance(pattern, int):
                # Bit 15 indica um único metatile, sem entrada na tabela de arte.
                offset = 0x8000 | pattern
            else:
                # A grade virtual começa em (7,7).
                start = ((x + 7) & 1) | (((y + 7) & 1) << 1)
                row = pack("<4H", *(pattern[(i ^ start) % len(pattern)] for i in range(4)))
                offset = art.setdefault(row, patterns + 8 * len(art))
            areas += pack("<4BH", max(0, x + 7), end_x + 7, max(0, y + 7), end_y + 7, offset)
    return index + bytes(4) + areas + b"".join(art)


def background(game):
    data = bytearray(game.data)
    with TemporaryDirectory() as tmp:
        (Path(tmp) / "layouts.bin").write_bytes(table(game))
        subprocess.run(["arm-none-eabi-as", HERE / "fundo.s", "-o", "fundo.o"], cwd=tmp, check=True)
        subprocess.run(["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text",
                        "fundo.o", "fundo.bin"], cwd=tmp, check=True)
        code = (Path(tmp) / "fundo.bin").read_bytes()
    if not 0 < len(code) <= END - START or any(data[START:END]):
        raise ValueError("Espaço entre Atlas Oeste e a abertura indisponível")
    for site, old, new in CALLS:
        if data[site:site + 4] != common["call"](old, site):
            raise ValueError(f"Consulta de fundo alterada em {site:#x}")
        data[site:site + 4] = common["call"](new, site)
    data[START:START + len(code)] = code
    return bytes(data)


def build(base, out):
    import migrar

    from aplicar_edicoes import patch

    raw = migrar.pair(base)
    previous = json.loads(BASE.read_bytes())
    for ed, data in raw.items():
        if sha256(data).hexdigest() != previous[ed]["rom_sha256"]:
            raise ValueError("Usar o par do PR #359")
    with TemporaryDirectory() as tmp:
        before, folder, after = [Path(tmp) / n for n in ("base", "editor", "final")]
        migrar.export(before, raw)
        migrar.check_archive(before, base / migrar.ARCHIVE.name)
        game = Campaign(raw["Normal"])
        prepared = {ed: background(Campaign(data)) for ed, data in raw.items()}
        migrar.export(folder, prepared)
        paths = set()
        for key, rows in edits().items():
            lid = game.lids[key]
            if any((old ^ new) & 0xFC00 for x, y, old, new in rows):
                raise ValueError(f"Altura ou colisão de J{lid}")
            common["edit"](folder, lid, game.names[key], rows)
            paths.add(f"data/layouts/J{lid}/map.bin")
        if set(migrar.differences(before, folder)) != paths:
            raise ValueError("Mudança fora dos três layouts")
        final = {ed: patch(data, folder, paths) for ed, data in prepared.items()}
        migrar.export(after, final)
        if diff := migrar.differences(after, folder):
            raise ValueError(diff)
        migrar.save_pair(out, raw, final, paths, after)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
