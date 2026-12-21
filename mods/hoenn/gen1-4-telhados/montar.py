"""Corrigir a passagem atrás de beirais, copas e toldo nas áreas editadas."""

from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from shutil import copytree
from struct import iter_unpack, pack_into, unpack_from
from subprocess import run
from tempfile import TemporaryDirectory
import json, sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools" / n) for n in ("porymap", "hoenn")]

common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
CINNABAR = (37, 8)
CODE, TABLE, END = 0x154B000, 0x154B100, 0x154C000
# (grupo, número), início do beiral, largura, elevação da passagem.
# 1 = Surf, 3 = terra ou cais, 5 = patamar de Ever Grande.
GYMS = [
    ((0, 1), 10, 17, 6, 3),
    ((0, 5), 44, 21, 6, 3),
    ((0, 8), 8, 50, 6, 5),
    ((0, 13), 11, 18, 6, 3),
    ((37, 4), 24, 9, 6, 3),
    ((37, 14), 1, 14, 6, 3),
    ((37, 18), 2, 13, 6, 3),
]
PORTS = [
    ((0, 6), 3, 26, 5, 3),
    ((0, 7), 20, 39, 7, 1),
    ((0, 19), 13, 47, 7, 3),
    ((76, 58), 0, 7, 7, 3),
    ((37, 0), 15, 18, 7, 1),
    (CINNABAR, 5, 11, 6, 3),
    ((37, 13), 2, 8, 7, 1),
    ((37, 15), 2, 28, 7, 1),
    ((37, 16), 14, 13, 7, 3),
    ((37, 17), 17, 13, 7, 3),
    ((37, 18), 3, 23, 7, 3),
    ((37, 37), 1, 10, 7, 1),
    ((37, 44), 61, 6, 7, 3),
    ((37, 46), 22, 0, 7, 1),
    ((37, 49), 4, 13, 7, 1),
    ((76, 17), 8, 35, 7, 3),
    ((96, 9), 19, 9, 7, 3),
]
# A fileira de cima da banca no mercado de Dewford. Os postes estão abaixo.
AWNING = ((0, 22), 0, 13, 4, 3)
# Ginásio de Cinnabar. Manter as seis colunas, as quatro fileiras e a água em y=0.
ROOF = (CINNABAR, 17, 1, 6, 3)
PALLET = (37, 0)
FALLARBOR = (0, 13)
R114 = (0, 29)
# Somente copas expostas por edições que têm acesso pelo chão ou pela água.
# Excluir peças sobre troncos, o miolo da mata e as encostas de fundo da 97.
TREES = [
    # Em (0..1,21), os troncos e a parede do Mart fecham todos os acessos.
    *((PALLET, 0, y, 2, 3) for y in (12, 15, 18)),
    *((PALLET, 24, y, 2, 3) for y in (6, 9, 12, 15, 18, 21)),
    (PALLET, 0, 24, 6, 3),
    (PALLET, 0, 27, 6, 3),
    (PALLET, 18, 29, 8, 3),
    (FALLARBOR, 0, 26, 20, 3),
    ((0, 28), 0, 18, 2, 3),
    (R114, 29, 17, 2, 3),
    (R114, 32, 17, 4, 3),
    (R114, 3, 18, 4, 1),
    (R114, 36, 19, 4, 3),
    (R114, 30, 20, 6, 3),
    (R114, 36, 21, 4, 3),
    (R114, 36, 23, 4, 3),
    (R114, 38, 25, 2, 3),
]
ROWS = [*GYMS, *PORTS, ROOF, AWNING, *TREES]


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def prepare(game):
    from mapa import pointer, terrain

    buf = bytearray(game.data)
    changes = defaultdict(list)
    owners = defaultdict(set)
    edits = {}

    def block(lid, t):
        cut = game.limits[lid][0]
        s = pointer(buf, game.layouts[lid] + (20 if t >= cut else 16))
        idx = t - cut if t >= cut else t
        stride = 4 if cut == 640 else 2
        return (
            pointer(buf, s + 12) + 16 * idx,
            pointer(buf, s + 16) + stride * idx,
            stride,
        )

    def attr(key, x, y, idx, behavior):
        pos, addr, stride = block(game.lids[key], idx)
        if addr in edits and edits[addr] != (stride, behavior):
            raise ValueError("Metatile com terrenos incompatíveis")
        owners[addr].add((game.lids[key], x, y))
        edits[addr] = (stride, behavior)
        return pos

    def get(key, x, y):
        layout = game.layouts[game.lids[key]]
        width = unpack_from("<I", buf, layout)[0]
        return unpack_from("<H", buf, pointer(buf, layout + 12) + 2 * (y * width + x))[
            0
        ]

    def put(key, x, y, value):
        old = get(key, x, y)
        if value != old:
            changes[key].append((x, y, old, value))

    # A última fileira de Pallet é seguida pelos troncos da Rota 21 Norte
    # até a coluna 23. O limite leste da cidade vai até a coluna 25.
    if any(not get((37, 39), x, 0) & 0xC00 for x in range(18, 24)):
        raise ValueError("Divisa da Rota 21 mudou")
    for row in ROWS:
        key, x, y, w, level = row
        if list(game.lids.values()).count(game.lids[key]) != 1:
            raise ValueError(("Grade compartilhada", key))
        for i in range(x, x + w):
            old = get(key, i, y)
            if (old & 0xC00) != 0x400 or (
                (key, y) != (PALLET, 29) and not get(key, i, y + 1) & 0xC00
            ):
                raise ValueError(("Conferir topo e base", key, i, y))
            t = old & 1023
            _, addr, stride = block(game.lids[key], t)
            behavior = int.from_bytes(buf[addr : addr + stride], "little")
            if row in TREES:
                crown = 14 if key == PALLET else 0x2CC if level == 1 else 0x206
                if t != crown + (i - x) % 2 or behavior != (0x15 if level == 1 else 0):
                    raise ValueError(("Conferir copa", key, i, y))
            elif row == ROOF:
                if t != (0x281, 0x282, 0x283, 0x283, 0x283, 0x284)[i - x]:
                    raise ValueError(("Conferir acabamento", key, i, y))
                # Os quatro blocos exclusivos tinham partes de rocha e de água
                # sob a cobertura. Usar a continuação da margem de (16,1).
                pos = attr(key, i, y, t, 0)
                ground = block(game.lids[key], 0x134 if t == 0x284 else 0x133)[0]
                buf[pos : pos + 8] = buf[ground : ground + 8]
            elif behavior:
                raise ValueError(("Camada de desenho diferente", key, i, y))
            elif level == 1:
                # Mesmo comportamento da água local sem mudar a camada superior.
                attr(key, i, y, t, 0x10 if stride == 2 else 0x02000415)
            put(key, i, y, level << 12 | t)
    # Bancos compartilhados. Verificar todas as referências da grade e da
    # borda antes de gravar atributos ou artes que possam atingir outro mapa.
    seen = defaultdict(set)
    for l, layout in game.layouts.items():
        w, h, b, z, fr, *_ = terrain(game.data, layout)
        cut, stride = (640, 4) if fr else (512, 2)
        start = pointer(buf, pointer(buf, layout + 20) + 16)
        if not any(start <= a < start + stride * (1024 - cut) for a in edits):
            continue
        for n, (v,) in enumerate(iter_unpack("<H", b + z)):
            t = v & 1023
            a = start + (t - cut) * stride
            if t >= cut and a in edits:
                seen[a].add((l, n % w, n // w))
    if seen != owners:
        raise ValueError(
            (
                "Bloco compartilhado fora do escopo",
                [(hex(a), seen[a] ^ s) for a, s in owners.items() if seen[a] != s],
            )
        )
    for addr, (stride, behavior) in edits.items():
        pack_into("<H" if stride == 2 else "<I", buf, addr, behavior)
    return bytes(buf), dict(changes)


def hook(buf, table, code):
    if (
        unpack_from("<II", buf, 0x51EE24) != (0x08520000, 0x08477D95)
        or any(buf[CODE:END])
        or len(code) > TABLE - CODE
        or len(table) > END - TABLE
    ):
        raise ValueError("Reserva de Continue divergente")
    buf[CODE : CODE + len(code)] = code
    buf[TABLE : TABLE + len(table)] = table
    pack_into("<I", buf, 0x51EE28, 0x08000001 + CODE)


def assemble():
    with TemporaryDirectory() as tmp:
        run(
            ["arm-none-eabi-as", HERE / "retomar.s", "-o", "view.o"],
            cwd=tmp,
            check=True,
        )
        run(
            [
                "arm-none-eabi-objcopy",
                "-O",
                "binary",
                "-j",
                ".text",
                "view.o",
                "view.bin",
            ],
            cwd=tmp,
            check=True,
        )
        return (Path(tmp) / "view.bin").read_bytes()


def build(base, out):
    import migrar
    from aplicar_edicoes import patch

    raw = migrar.pair(base)
    manifest = json.loads(
        (HERE.parent / "gen1-4-moradias/manifest.json").read_bytes()
    )
    if any(
        sha256(b).hexdigest() != manifest[ed]["rom_sha256"] for ed, b in raw.items()
    ):
        raise ValueError("Use as ROMs do #326")
    game, hard = migrar.common(raw)
    normal, entries = prepare(game)
    difficult, check = prepare(hard)
    if entries != check:
        raise ValueError("Grades diferentes")
    prepared = {"Normal": normal, "Hard": difficult}
    tables = run_path(str(HERE.parent / "gen1-4-mar-aberto/montar.py"))["tables"]
    table = tables(entries, game)
    code = assemble()
    with TemporaryDirectory() as tmp:
        before, ref, folder, after = [
            Path(tmp) / n for n in ("base", "recursos", "editor", "final")
        ]
        migrar.export(before, raw)
        migrar.check_archive(before, base / migrar.ARCHIVE.name)
        migrar.export(ref, prepared)
        copytree(ref, folder)
        for key, rows in entries.items():
            common["edit"](folder, game.lids[key], game.names[key], rows)
        files = migrar.differences(ref, folder)
        if files != {f"data/layouts/J{game.lids[k]}/map.bin" for k in entries}:
            raise ValueError(files)
        final = {}
        for ed, rom in prepared.items():
            data = bytearray(patch(rom, folder, files))
            hook(data, table, code)
            final[ed] = bytes(data)
        migrar.export(after, final)
        if diff := migrar.differences(after, folder):
            raise ValueError(diff)
        migrar.save_pair(out, raw, final, migrar.differences(before, after), after)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
