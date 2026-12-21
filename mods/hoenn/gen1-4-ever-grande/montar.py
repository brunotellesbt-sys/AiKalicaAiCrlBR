"""Poké Mart de Ever Grande, encostas da praça e Surf nas Rotas 127 e 128."""

from collections import defaultdict
from hashlib import sha256
import json
import re
from pathlib import Path
from runpy import run_path
from shutil import copytree
from struct import pack, pack_into, unpack_from
from subprocess import run
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools" / n) for n in ("porymap", "hoenn")]
from mapa import pointer

common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
CITY, NORTH, SOUTH = (0, 8), (0, 42), (0, 43)
MART, MODEL = (96, 95), (15, 4)
ROM = 0x08000000
RESUME, GPS, SHOP = 0x51AB00, 0x51ABA8, 0x51AC00
WATER, REEF = 0x1170, 0x15F9


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def grid(game):
    changes = defaultdict(list)

    def row(key, x, y, *values):
        p = game.layouts[game.lids[key]]
        w, h = unpack_from("<II", game.data, p)
        assert 0 <= y < h and 0 <= x <= w - len(values)
        base = pointer(game.data, p + 12)
        for i, value in enumerate(values, x):
            (old,) = unpack_from("<H", game.data, base + 2 * (i + w * y))
            if old != value:
                changes[key].append((i, y, old, value))

    # Mesmo beiral transitável de Mossdeep, no nível da praça.
    row(CITY, 20, 45, 0x5028, 0x5029, 0x5029, 0x502B)
    row(CITY, 20, 46, 0x430, 0x431, 0x432, 0x433)
    row(CITY, 20, 47, 0x438, 0x439, 0x43A, 0x43B)
    row(CITY, 20, 48, 0x460, 0x441, 0x442, 0x443)
    row(CITY, 28, 52, 0x56C5)
    # Paredões acima e abaixo do ginásio.
    row(CITY, 6, 47, 0x5290, 0x5291, 0x5292)
    row(CITY, 5, 48, 0x47B, 0x479, 0x479, 0x479, 0x479, 0x47C, 0x47C, 0x47A)
    row(CITY, 5, 56, 0x473, 0x5001)
    row(CITY, 5, 57, 0x473, *([0x5001] * 9))
    row(CITY, 5, 58, 0x47B, *([0x479] * 8), 0x47A)
    row(
        CITY,
        5,
        59,
        0x470,
        0x5290,
        0x5291,
        0x5292,
        0x5293,
        0x5294,
        0x5295,
        0x5294,
        0x474,
        0x47D,
    )
    row(CITY, 5, 60, 0x47B, *([0x479] * 6), 0x47A, 0x4A9)
    row(CITY, 5, 61, 0x470, 0x5292, 0x5291, 0x5290, 0x5293, 0x474, 0x47D)
    row(CITY, 5, 62, 0x47B, *([0x479] * 4), 0x47A, 0x4A9)
    for y in (78, 79):
        row(CITY, 13, y, *([WATER] * 4))

    # Pé da montanha a norte de Coast 19. Manter livre a linha 30.
    row(NORTH, 75, 29, 0x1582, 0x479, 0x479, 0x479, 0x1584)
    # Apenas a face acessível dos blocos de água que já tinham colisão.
    for y in range(54, 58):
        row(NORTH, 79, y, REEF)
    row(NORTH, 78, 58, REEF, REEF)
    row(NORTH, 78, 59, REEF)
    row(NORTH, 77, 72, REEF, REEF, REEF)

    # Retirar rochas inteiras junto à praia, respeitando os dois fundos.
    for x, y, block in (
        (68, 28, 0x319E),
        (73, 28, 0x319E),
        (78, 27, WATER),
        (80, 28, WATER),
        (77, 30, WATER),
    ):
        for dy in (0, 1):
            row(SOUTH, x, y + dy, block, block)
    return changes


def market(game, buf):
    # Um novo cabeçalho preserva os dois interiores residenciais e seus scripts.
    group = pointer(buf, 0x1516C90 + 4 * MART[0])
    slot = group + 4 * MART[1]
    if group != 0x153F000 or any(buf[slot : slot + 4]) or game.lids[MODEL] != 63:
        raise ValueError("Conferir grupo do comércio")
    town, model = game.headers[CITY], game.headers[MODEL]
    outside, events = (pointer(buf, h + 4) for h in (town, model))
    door = pointer(buf, outside + 8) + 5 * 8
    if unpack_from("<hh", buf, door) != (21, 48) or buf[outside + 3] != 6:
        raise ValueError("A praça mudou")
    buf[door + 5 : door + 8] = bytes((0, MART[1], MART[0]))
    head, inside, exits, signs = SHOP, SHOP + 28, SHOP + 48, SHOP + 64
    buf[head : head + 28] = buf[model : model + 28]
    buf[head + 20] = buf[town + 20]
    pack_into("<I", buf, slot, ROM + head)
    pack_into("<I", buf, head + 4, ROM + inside)
    # Apenas o atendente, com o estoque de Sootopolis. Os dois tapetes
    # devolvem à porta 5, independentemente do lado usado para sair.
    pack_into(
        "<4B4I",
        buf,
        inside,
        1,
        2,
        0,
        0,
        ROM + pointer(buf, events + 4),
        ROM + exits,
        0,
        0,
    )
    for i in range(2):
        pack_into("<hhBBBB", buf, exits + 8 * i, 3 + i, 7, 0, 5, CITY[1], CITY[0])
    old = pointer(buf, outside + 16)
    buf[signs : signs + 72] = buf[old : old + 72]
    for i in range(2):
        pack_into("<hhBBHI", buf, signs + 72 + i * 12, 22 + i, 48, 0, 1, 0, 0x0838C214)
    pack_into("<I", buf, outside + 16, ROM + signs)
    buf[outside + 3] = 8


def family_access(game, buf):
    """Na base #331 a porta 5 ainda era a única entrada da segunda família.

    Ligar as duas salas existentes até a integração dos andares da L1 (#328).
    Os pisos J59 e J60 são compartilhados com outras cidades. Desenhar a
    escada no carregamento local, como parte do script de cada sala.
    """
    for floor, x in enumerate((6, 4)):
        key = 86, floor
        head = game.headers[key]
        events, scripts = (pointer(buf, head + j) for j in (4, 8))
        if buf[events + 1] != 2 or scripts != (0x1544888, 0x3F3187)[floor]:
            raise ValueError("Rever o acesso após a montagem dos andares da L1")
        start = 0x51AD00 + floor * 0x100
        if any(buf[start : start + 0x100]):
            raise ValueError("Sem espaço para as escadas")
        # Manter os dois tapetes de saída do térreo. Só a escada une as salas.
        i = 0 if floor else 2
        old = pointer(buf, events + 8)
        if not floor:
            buf[start : start + 16] = buf[old : old + 16]
        pack_into("<hhBBBB", buf, start + 8 * i, x, 1, 0, 2 - i, 1 - floor, 86)
        pack_into("<I", buf, events + 8, ROM + start)
        buf[events + 1] = i + 1

        # MAP_SCRIPT_ON_LOAD. O script de Steven continua compondo a sala de baixo.
        blocks = [
            (x - 1, 1, 0x20A, 1),
            (x, 1, 0x219 if floor else 0x20B, 0),
            (x + 1, 1, 0x20C, 1),
        ]
        if floor:
            blocks.extend([(5, 0, 0x205, 1), (3, 7, 0x223, 0), (4, 7, 0x223, 0)])
        code = b"".join(pack("<B4H", 0xA2, *t) for t in blocks)
        code += b"\x02" if floor else pack("<BI", 5, ROM + pointer(buf, scripts + 1))
        pack_into("<I", buf, head + 8, ROM + start + 24)
        pack_into("<BIB", buf, start + 24, 1, ROM + start + 32, 0)
        buf[start + 32 : start + 32 + len(code)] = code


def prepare(game):
    buf = bytearray(game.data)
    if any(buf[RESUME : SHOP + 256]):
        raise ValueError("Reserva ocupada")
    market(game, buf)
    family_access(game, buf)
    bank = pointer(buf, game.layouts[9] + 20)
    art = pointer(buf, bank + 12) + 16 * 0xC4
    attr = pointer(buf, bank + 16) + 2 * 0xC4
    # Copiar só o poste do toldo. Conservar o piso à direita da vendedora.
    buf[art + 24 : art + 32] = buf[art + 8 : art + 16]
    buf[attr + 2 : attr + 4] = buf[attr : attr + 2]

    table = 0x479B00
    (count,) = unpack_from("<I", buf, table)
    values = set(unpack_from(f"<{count}I", buf, table + 4))
    for x in (*range(-7, 0), *range(8, 15)):
        values.add((94 << 24) | (54 << 16) | ((x + 7) << 8) | 7)
    end = table + 4 * (1 + len(values))
    if end > 0x47A400 or any(buf[table + 4 * (count + 1) : end]):
        raise ValueError("Sem espaço para a orla")
    pack_into(f"<{1+len(values)}I", buf, table, len(values), *sorted(values))
    hook = run_path(str(HERE.parent / "gen1-4-praias/hooks.py"))["compile_hook"]
    code = hook(0, 0x47A600, HERE / "continuar.c")
    with TemporaryDirectory() as tmp:
        run(["arm-none-eabi-as", HERE / "rota.s", "-o", "gps.o"], cwd=tmp, check=True)
        run(
            [
                "arm-none-eabi-objcopy",
                "-O",
                "binary",
                "-j",
                ".text",
                "gps.o",
                "gps.bin",
            ],
            cwd=tmp,
            check=True,
        )
        gps = (Path(tmp) / "gps.bin").read_bytes()
    call = common["call"]
    for site, old, start, limit, data in (
        (0x46E036, 0x47A600, RESUME, GPS, code),
        (0x46E010, 0x51ED00, GPS, SHOP, gps),
    ):
        if len(data) > limit - start or buf[site : site + 4] != call(old, site):
            raise ValueError(("Revisar gancho", hex(site), len(data)))
        buf[site : site + 4] = call(start, site)
        buf[start : start + len(data)] = data
    chart_route(buf)
    return bytes(buf)


def chart_route(buf):
    from atlas_journey import read, encode

    # Trecho de mar entre a bifurcação da Rota 128 e a areia de Ever Grande.
    # Parar no primeiro pixel da costa em cada escala.
    for scale, stop in ((1, 133), (2, 265)):
        pixels = read(buf, scale)
        for y in range(96 * scale, 97 * scale):
            i = y * 224 * scale
            for x in range(129 * scale, stop):
                if pixels[i + x] != 1:
                    raise ValueError("A costa do Atlas mudou")
                pixels[i + x] = 2
        encode(buf, pixels, scale)


def build(base, out):
    import migrar
    from aplicar_edicoes import patch
    from atlas_journey import chart

    raw = migrar.pair(base)
    manifest = json.loads(
        (HERE.parent / "gen1-4-cerulean-cais/manifest.json").read_bytes()
    )
    if any(
        sha256(b).hexdigest() != manifest[ed]["rom_sha256"] for ed, b in raw.items()
    ):
        raise ValueError("Use as ROMs do #331")
    game, hard = migrar.common(raw)
    entries = grid(game)
    if entries != grid(hard):
        raise ValueError("Grades diferentes")
    prepared = {"Normal": prepare(game), "Hard": prepare(hard)}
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
        coast = border(folder, game, CITY)
        files = migrar.differences(ref, folder)
        if files != {coast} | {
            f"data/layouts/J{game.lids[k]}/map.bin" for k in entries
        }:
            raise ValueError(files)
        final = {}
        for ed, rom in prepared.items():
            data = bytearray(patch(rom, folder, files))
            final[ed] = bytes(data)
        migrar.export(after, final)
        if diff := migrar.differences(after, folder):
            raise ValueError(diff)
        old, new = migrar.files(before), migrar.files(after)
        extra = {
            f"data/maps/EverGrandeCity_Mart/{f}" for f in ("map.json", "scripts.inc")
        }
        if new.keys() - old.keys() != extra or old.keys() - new.keys():
            raise ValueError("Conferir o novo interior de Ever Grande")
        paths = extra | {
            f for f, path in old.items() if path.read_bytes() != new[f].read_bytes()
        }
        migrar.save_pair(out, raw, final, paths, after)
        preview = chart(final["Normal"])
        (out / "atlas.png").write_bytes(preview)
        manifest = out / "montagem/manifest.json"
        report = json.loads(manifest.read_bytes())
        report["atlas_sha256"] = sha256(preview).hexdigest()
        manifest.write_text(json.dumps(report, indent=2) + "\n")


def border(editor, game, k):
    from testar import execute

    name = game.names[k]
    target = editor / f"data/layouts/J{game.lids[k]}/border.bin"
    if target.read_bytes() != pack("<H", 0x170) * 4:
        raise ValueError(f"Borda de {name} divergente")
    cfg = editor / "porymap.user.cfg"
    old = cfg.read_bytes()
    js = editor / "borda.js"
    try:
        cfg.write_text(
            f"recent_map_or_layout={name}\nuse_encounter_json=1\ncustom_scripts=borda.js:1\n"
        )
        script = (HERE.parent / "gen1-4-encosta/borda.js").read_text()
        js.write_text(
            "const width=2, height=2, cells=Array(4).fill(0x15F9);\n"
            + script.replace("TwoIsland_Frlg", name)
        )
        with TemporaryDirectory() as temp:
            execute("porymap", Path(temp), editor, "BORDA_OK")
            result = re.findall(r"BORDA ([0-9,]+)", (Path(temp) / "log").read_text())
    finally:
        cfg.write_bytes(old)
        js.unlink(missing_ok=True)
    ids = [int(v) for row in result for v in row.split(",")]
    if ids != [0x1F9] * 4:
        raise ValueError(result)
    # A API de bordas do Porymap fornece somente os dez bits gráficos.
    target.write_bytes(pack("<4H", *(0x1400 | v for v in ids)))
    return target.relative_to(editor).as_posix()


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
