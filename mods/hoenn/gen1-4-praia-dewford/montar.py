"""Praia da banca da Rota 107 e passagem a pé em Cinnabar."""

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
DEWFORD, ROTA20 = (0, 22), (37, 38)
CODE, TABLE, END = 0x154B800, 0x154B900, 0x154C000


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def prepare(game):
    from mapa import pointer, terrain

    buf = bytearray(game.data)
    changes = defaultdict(list)
    owners = defaultdict(set)

    def art(lid, t):
        cut = game.limits[lid][0]
        bank = pointer(buf, game.layouts[lid] + (20 if t >= cut else 16))
        return pointer(buf, bank + 12) + 16 * (t - cut if t >= cut else t)

    def cell(key, x, y):
        layout = game.layouts[game.lids[key]]
        w, h = unpack_from("<II", buf, layout)
        if not (0 <= x < w and 0 <= y < h):
            raise ValueError((key, x, y))
        return unpack_from("<H", buf, pointer(buf, layout + 12) + 2 * (x + w * y))[0]

    def put(key, x, y, value):
        changes[key].append((x, y, cell(key, x, y), value))

    def own(key, x, y):
        pos = art(game.lids[key], cell(key, x, y) & 1023)
        owners[pos].add((game.lids[key], x, y))
        return pos

    for key, lid in [(CINNABAR, 489), (DEWFORD, 23), (ROTA20, 511)]:
        if game.lids[key] != lid or list(game.lids.values()).count(lid) != 1:
            raise ValueError(("Layout compartilhado ou movido", key))

    # Na coluna do poste direito, o toldo cobre só a metade esquerda.
    # A espuma da praia continua na metade livre e vira na altura da ponte.
    for y, expected in enumerate((0x3287, 0x36E2, 0x36E4), 13):
        if cell(DEWFORD, 3, y) != expected:
            raise ValueError("Banca mudou de posição")
        p = own(DEWFORD, 3, y)
        wave = (0x9FFE, 0x9219) if y < 15 else (0x9A05, 0x9A01)
        pack_into("<4H", buf, p, 0x5108, 0x41C7, 0x5118, 0x41C6)
        for i, t in enumerate(wave):
            pack_into("<H", buf, p + 10 + 4 * i, t)

    # Completar a curva acima da banca sem alterar o bloco reto compartilhado.
    curve = art(23, 0x2E7)
    attrs23 = pointer(buf, pointer(buf, game.layouts[23] + 20) + 16)
    curve_attr = attrs23 + 2 * 0xE7
    if (
        any(buf[curve : curve + 16])
        or any(buf[curve_attr : curve_attr + 2])
        or cell(DEWFORD, 3, 12) != 0x3241
    ):
        raise ValueError("Conferir curva do porto")
    owners[curve] = set()
    pack_into(
        "<8H",
        buf,
        curve,
        0x41C6,
        0x41C7,
        0x41C7,
        0x41C6,
        0x9219,
        0x920B,
        0x9201,
        0x9218,
    )
    buf[curve_attr : curve_attr + 2] = buf[attrs23 + 0x82 : attrs23 + 0x84]
    put(DEWFORD, 3, 12, 0x32E7)

    # A margem passa uma casa para norte e contorna a placa a leste.
    for x in range(15, 24):
        put(CINNABAR, x, 0, 0x3133 if x < 23 else 0x3134)
    put(CINNABAR, 16, 1, 0x3008)
    for x in range(17, 23):
        p = own(CINNABAR, x, 1)
        q = art(489, 8 + cell(CINNABAR, x, 1) % 2)
        buf[p : p + 8] = buf[q : q + 8]
    for y in range(1, 7):
        put(CINNABAR, 23, y, 0x3008 + y % 2)
    # A água da primeira coluna da Rota 20 desenha a face da margem.
    # Conservar o bloqueio dos dois recifes ao norte e a água do nadador.
    # Sobre a água animada, combinar a borda da 0x12A e a pedra da 0x243.
    # Só ocupar 0x2E6 se o desenho e o atributo estiverem vazios e nenhuma
    # grade ou borda do banco já o utilizar (owners vazio na verificação).
    rock = art(511, 0x2E6)
    bank = pointer(buf, game.layouts[511] + 20)
    attr = pointer(buf, bank + 16) + 4 * (0x2E6 - 640)
    if any(buf[rock : rock + 16]) or any(buf[attr : attr + 4]):
        raise ValueError("Bloco reservado para a pedra com margem já ocupado")
    owners[rock] = set()
    bank_rock = art(511, 0x243)
    edge = art(511, 0x12A)
    buf[rock : rock + 16] = buf[bank_rock : bank_rock + 16]
    for offset in (0, 4):
        buf[rock + offset : rock + offset + 2] = buf[
            edge + 8 + offset : edge + 10 + offset
        ]
    pack_into("<I", buf, attr, 0x02000415)
    for y in range(7):
        put(ROTA20, 0, y, 0x16E6 if y < 2 else 0x112A)
    put(ROTA20, 0, 7, 0x1131)
    put(CINNABAR, 23, 7, 0x1120)

    seen = defaultdict(set)
    for lid, layout in game.layouts.items():
        w, h, grid, border, fr, *_ = terrain(game.data, layout)
        cut = 640 if fr else 512
        start = art(lid, cut)
        # Três bancos secundários usam a mesma tabela de atributos.
        stride = 4 if fr else 2
        attrs = pointer(buf, pointer(buf, layout + 20) + 16)
        uses_attr = attrs <= attr < attrs + stride * (1024 - cut)
        uses_curve = attrs <= curve_attr < attrs + stride * (1024 - cut)
        if (
            not uses_attr
            and not uses_curve
            and not any(start <= a < start + 16 * (1024 - cut) for a in owners)
        ):
            continue
        for n, (value,) in enumerate(iter_unpack("<H", grid + border)):
            t = value & 1023
            if t >= cut and attrs + stride * (t - cut) == curve_attr:
                raise ValueError(("Atributo da curva compartilhado", lid, t))
            if t >= cut and attr <= attrs + stride * (t - cut) < attr + 4:
                raise ValueError(("Atributo de recife compartilhado", lid, t))
            pos = start + 16 * (t - cut)
            if t >= cut and pos in owners:
                seen[pos].add((lid, n % w, n // w))
    if {k: v for k, v in owners.items() if v} != seen:
        raise ValueError(("Uso fora do recorte", seen, owners))
    return bytes(buf), dict(changes)


def hook(buf, table, code):
    if (
        unpack_from("<II", buf, 0x51EE24) != (0x08520000, 0x0954B001)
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
    manifest = json.loads((HERE.parent / "gen1-4-telhados/manifest.json").read_bytes())
    if any(
        sha256(b).hexdigest() != manifest[ed]["rom_sha256"] for ed, b in raw.items()
    ):
        raise ValueError("Use as ROMs do #329")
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
        # Ativar o filtro de mar aberto já usado nas ilhas. Em Cinnabar
        # ele descarta os recifes projetados além da linha de contorno.
        border = run_path(str(HERE.parent / "gen1-4-divisas-mar/montar.py"))["border"]
        coast = border(folder, game, CINNABAR)
        files = migrar.differences(ref, folder)
        if files != {coast} | {
            f"data/layouts/J{game.lids[k]}/map.bin" for k in entries
        }:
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
