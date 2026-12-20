"""Surf de Six Island, contorno da Rota 122 e Mirage Island permanente."""

import json
import subprocess
import sys
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
from runpy import run_path
from struct import pack, pack_into, unpack_from
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools" / p) for p in ("porymap", "hoenn")]
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
prior = run_path(str(HERE.parent / "gen1-4-rotas-surf/montar.py"))
PATH, SEA, ISLAND = (37, 56), (95, 95), (0, 45)
CHANNEL = {PATH: ("right", 31, SEA), SEA: ("left", -31, PATH)}
ROM, CODE, GRID = 0x08000000, 0x516000, 0x516300
WATER, REEF, OCEAN = 0x112B, 0x1643, 0x152B


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def cells(raw):
    from mapa import terrain

    # A passagem abre em pequenas enseadas, sem fechar as cinco faixas centrais.
    path = []
    for x in range(24, 56):
        north = 40 - (28 <= x <= 37) - (31 <= x <= 34) - (46 <= x <= 50)
        south = 46 + (26 <= x <= 30) + (37 <= x <= 48) + (39 <= x <= 44)
        for y in range(north, south + 1):
            path.append((x, y, OCEAN, REEF if y in (north, south) else WATER))
    # Marcar o limite a leste de Water Path com uma única fileira.
    # Onde a costa original já tem rocha, não duplicar o contorno.
    old_path = terrain(raw, 0x13CC338)[2]
    for y in range(100):
        coast = unpack_from("<H", old_path, 48 * y + 46)[0]
        if not 40 <= y <= 46 and not coast & 0xC00:
            path.append((24, y, OCEAN, REEF))
    # Aproveitar a ilha nativa sem restaurar as antigas bordas da Rota 130.
    before = terrain(raw, 0x133B8D0)[2]
    native = terrain(raw, 0x13086E8)[2]
    island = []
    # Incluir as duas metades das pedras cortadas pelo limite do recorte.
    for y in range(1, 32):
        columns = (28, 29, 58, 59) if y == 31 else range(16, 64)
        for x in columns:
            i = 2 * (80 * y + x)
            a, b = (unpack_from("<H", grid, i)[0] for grid in (before, native))
            if a != b:
                island.append((x, y, a, b))
    return {
        PATH: path,
        SEA: [(0, y, REEF, WATER) for y in range(10, 15)],
        ISLAND: island,
    }


def draw(raw):
    import atlas_journey as atlas

    rom = bytearray(raw)
    for z in (1, 2):
        pixels = atlas.read(raw, z)

        def rect(x1, y1, x2, y2, color=2, *, pixels=pixels, z=z):
            for y in range(y1, y2 + 1):
                a = y * 224 * z + x1
                pixels[a : a + x2 - x1 + 1] = bytes([color]) * (x2 - x1 + 1)

        # Duas margens do Monte Pira. Conservar o miolo verde em ambas as escalas.
        if z == 1:
            rect(87, 79, 92, 79)
            rect(87, 80, 87, 83)
            rect(92, 80, 92, 82)
            rect(87, 83, 92, 83)
            rect(199, 97, 203, 97)
        else:
            rect(174, 158, 186, 159)
            rect(174, 160, 175, 166)
            rect(185, 160, 186, 166)
            rect(174, 166, 186, 167)
            rect(398, 194, 406, 195)
        # Ilha com areia ao sul e interior verde, ao norte da linha de Surf.
        for j, row in enumerate((" 33 ", "3553", "4aa4")):
            for i, ch in enumerate(row):
                if ch != " ":
                    x, y = (115 + i) * z, (95 + j) * z
                    rect(x, y, x + z - 1, y + z - 1, int(ch, 16))
        atlas.encode(rom, pixels, z)
    return bytes(rom)


def prepare(raw, code):
    from campanha import DIRECTIONS, Campaign, pointer

    game = Campaign(raw)
    data = bytearray(raw)
    if len(code) > 0x1A0 or any(data[CODE : GRID + 56 * 100 * 2]):
        raise ValueError("Reserva ocupada")
    data[CODE : CODE + len(code)] = code
    call = common["call"]
    for addr, old, new in (
        (0x46E010, 0x477F00, CODE),
        (0x46E036, 0x478180, CODE + 0x70),
        (0x1A6F50, 0x477FA0, CODE + 0x158),
    ):
        if raw[addr : addr + 4] != call(old, addr):
            raise ValueError("Desvio anterior divergente")
        data[addr : addr + 4] = call(new, addr)
    # A mesma consulta de presença rege o observador e o script da ilha.
    # Usar J263 inclusive no ramo positivo e nas câmeras dos mapas vizinhos.
    special = 0x292950 + 4 * 0xD4
    if pointer(raw, special) != 0x225261 or raw[0x2B0BCD:0x2B0BD1] != bytes.fromhex(
        "a72e0002"
    ):
        raise ValueError("Condição da Mirage Island divergente")
    pack_into("<I", data, special, ROM + CODE + 0x191)
    pack_into("<H", data, 0x2B0BCE, 263)
    point, x, y = prior["points"](raw)[ISLAND]
    if (x, y) != (117, 98) or pointer(raw, game.headers[ISLAND]) != 0x133B8D0:
        raise ValueError("Rota 130 divergente")
    label = prior["encoded"]("MIRAGE ISLAND - ROUTE 130")
    data[CODE + 0x1A0 : CODE + 0x1A0 + len(label)] = label
    data[point + 5] = 96
    pack_into("<I", data, point + 8, ROM + CODE + 0x1A0)
    layouts = [game.layouts[game.lids[k]] for k in CHANNEL]
    if layouts != [0x13CC338, 0x14D2474]:
        raise ValueError("Layouts divergentes")
    banks = [pointer(raw, l + 16) for l in layouts]
    if banks != [0x10B81E0, 0x10B8960] or len({raw[b : b + 12] for b in banks}) != 1:
        raise ValueError("Bancos primários incompatíveis")
    # Reservar espaço à direita no projeto. A geometria é pintada pelo Porymap.
    layout = layouts[0]
    old = pointer(raw, layout + 12)
    if unpack_from("<II", raw, layout) != (24, 100):
        raise ValueError("Water Path divergente")
    pack_into("<I", data, layout, 56)
    pack_into("<I", data, layout + 12, ROM + GRID)
    for y in range(100):
        start = GRID + y * 112
        data[start : start + 112] = (
            raw[old + 48 * y : old + 48 * (y + 1)] + pack("<H", OCEAN) * 32
        )
    for i, (key, (direction, delta, dest)) in enumerate(CHANNEL.items()):
        slot = CODE + 0x200 + 64 * i
        header = game.headers[key] + 12
        links = pointer(raw, header)
        first = pointer(raw, links + 4)
        n = unpack_from("<I", raw, links)[0]
        if n != 3 - i:
            raise ValueError("Número de conexões divergente")
        pack_into("<I", data, header, ROM + slot)
        pack_into("<II", data, slot, n + 1, ROM + slot + 8)
        end = slot + 8 + n * 12
        data[slot + 8 : end] = raw[first : first + 12 * n]
        pack_into("<IiBBxx", data, end, DIRECTIONS.index(direction), delta, *dest)
    return bytes(data)


def build(base, out):
    import migrar
    from aplicar_edicoes import patch
    from atlas_journey import atlas_files, chart, export_atlas
    from campanha import Campaign
    from projeto import write

    source = migrar.pair(base)
    manifest = json.loads(
        (HERE.parent / "gen1-4-rotas-surf/manifest.json").read_bytes()
    )
    if any(
        sha256(r).hexdigest() != manifest[ed]["rom_sha256"] for ed, r in source.items()
    ):
        raise ValueError("Usar as duas ROMs do PR 305")
    with TemporaryDirectory() as temp:
        root = Path(temp)
        before, editor, after = [root / k for k in ("antes", "editor", "depois")]
        obj = root / "surf.o"
        binary = root / "surf.bin"
        subprocess.run(["arm-none-eabi-as", HERE / "surf.s", "-o", obj], check=True)
        subprocess.run(
            ["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", obj, binary],
            check=True,
        )
        banks = {ed: prepare(raw, binary.read_bytes()) for ed, raw in source.items()}
        migrar.export(before, source)
        migrar.export(editor, banks)
        game = Campaign(banks["Normal"])
        paths = atlas_files(1) | atlas_files(2)
        export_atlas(editor, {ed: draw(raw) for ed, raw in banks.items()}, write)
        for k, rows in cells(source["Normal"]).items():
            lid = game.lids[k]
            print(game.names[k], len(rows), "blocos")
            with redirect_stdout(StringIO()):
                common["edit"](editor, lid, game.names[k], rows)
            paths.add(f"data/layouts/J{lid}/map.bin")
        final = {ed: patch(raw, editor, paths) for ed, raw in banks.items()}
        migrar.export(after, final)
        if diff := migrar.differences(after, editor):
            raise ValueError(f"Releitura divergente {diff}")
        changes = migrar.differences(before, after)
        print(sorted(changes))
        migrar.save_pair(out, source, final, changes, after)
        preview = chart(final["Normal"])
        (out / "montagem/atlas.png").write_bytes(preview)
        path = out / "montagem/manifest.json"
        report = json.loads(path.read_bytes())
        for ed in final:
            report[ed]["atlas_sha256"] = sha256(preview).hexdigest()
        path.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
