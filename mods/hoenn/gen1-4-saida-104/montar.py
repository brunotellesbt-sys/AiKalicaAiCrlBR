"""Ligar a Rota 104 ao braço de Petalburg Coast no projeto do Porymap do #307."""

from pathlib import Path
from runpy import run_path
from struct import pack, pack_into, unpack_from
from hashlib import sha256
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import sys, json, subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools" / k) for k in ("porymap", "hoenn")]
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
ROUTE, SEA = (0, 19), (93, 93)
# A coluna 0 é água bloqueada atrás do recife. O braço já tem cinco linhas livres.
EDITS = {
    ROUTE: [
        (x, y, old, 0x1170)
        for y in range(45, 50)
        for x, old in enumerate((0x1570, 0x15F9))
    ],
    SEA: [(31, y, 0x15F9, 0x1170) for y in range(18, 23)],
}
EDGES = {ROUTE: (3, 27, SEA), SEA: (4, -27, ROUTE)}
TABLE = 0x51EC00
CODE = 0x51ED00


def assemble():
    with TemporaryDirectory() as tmp:
        obj, raw = Path(tmp) / "passagem.o", Path(tmp) / "passagem.bin"
        subprocess.run(["arm-none-eabi-as", HERE / "passagem.s", "-o", obj], check=True)
        subprocess.run(
            ["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", obj, raw],
            check=True,
        )
        return raw.read_bytes()


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def edit(folder, game, entries):
    from campanha import DIRECTIONS

    for key, cells in entries.items():
        name, lid = game.names[key], game.lids[key]
        if list(game.lids.values()).count(lid) != 1:
            raise ValueError("Layout compartilhado")
        common["edit"](folder, lid, name, cells)
        if key not in EDGES:
            continue
        path = folder / f"data/maps/{name}/map.json"
        row = json.loads(path.read_bytes())
        side, off, target = EDGES[key]
        if any(e["direction"] == DIRECTIONS[side] for e in row["connections"]):
            raise ValueError("Divisa ocupada")
        row["connections"].append(
            dict(direction=DIRECTIONS[side], offset=off, map=game.ids[target])
        )
        path.write_text(json.dumps(row, indent=2) + "\n")

    catalog = folder / "journey/origem.json"
    info = json.loads(catalog.read_bytes())
    info["totais"]["connections"] += len(EDGES)
    catalog.write_text(json.dumps(info, indent=2) + "\n")


def patch(data, folder, entries):
    from campanha import Campaign
    from aplicar_edicoes import patch as apply_grid
    from build_gen1_4_good_rod import pointer

    game = Campaign(data)
    if pointer(data, pointer(data, game.headers[37, 5]) + 12) != 0x137CB98:
        raise ValueError("Grade de Vermilion deslocada")
    paths = {f"data/layouts/J{game.lids[k]}/map.bin" for k in entries}
    rom = bytearray(apply_grid(data, folder, paths))
    cursor = TABLE
    for k, cells in entries.items():
        desc, grid, _, _ = game.layout(game.lids[k])
        check = bytearray(grid)
        for x, y, old, new in cells:
            p = 2 * (x + y * desc["width"])
            if unpack_from("<H", grid, p)[0] != old:
                raise ValueError((k, x, y))
            pack_into("<H", check, p, new)
        if (folder / desc["blockdata_filepath"]).read_bytes() != check:
            raise ValueError("Grade inesperada")
        if k not in EDGES:
            continue
        field = game.headers[k] + 12
        old = pointer(data, field)
        count = unpack_from("<I", data, old)[0]
        records = pointer(data, old + 4)
        side, off, dest = EDGES[k]
        block = pack("<II", count + 1, 0x08000000 + cursor + 8)
        block += data[records : records + 12 * count] + pack(
            "<IiBBxx", side, off, *dest
        )
        if any(data[cursor : cursor + len(block)]):
            raise ValueError("Área ocupada")
        pack_into("<I", rom, field, 0x08000000 + cursor)
        rom[cursor : cursor + len(block)] = block
        cursor += len(block)
    call = run_path(str(HERE.parent / "gen1-4-repel/montar.py"))["call"]
    # O ajuste de rolagem depende da pilha e do ponto de chamada deste motor.
    if (
        data[0x135CBC:0x135CC8] != bytes.fromhex("f0b54546de464e465746e0b5")
        or data[0x136324:0x136328] != call(0x136324, 0x135CBC)
        or data[0x135D28:0x135D2C] != bytes.fromhex("202fe8d1")
        or game.layouts[20] != 0x12DF210
        or game.layouts[1514] != 0x14CBACC
    ):
        raise ValueError("Desenho ou layouts da divisa diferentes")
    code = assemble()
    legacy = run_path(str(HERE.parent / "gen1-4-mar-aberto/montar.py"))
    view = legacy["tables"]({k: v for k, v in entries.items() if k not in EDGES}, game)
    if cursor > CODE or len(code) > 0x200 or len(view) > 0x1100:
        raise ValueError((cursor, len(code), len(view)))
    for at, old, new in [
        (CODE, bytes(len(code)), code),
        (0x135D24, bytes.fromhex("1b061f0e"), call(0x135D24, CODE + 0x180)),
        (0x51EF00, bytes(len(view)), view),
        (0x46E010, call(0x46E010, 0x516000), call(0x46E010, CODE)),
        (0x4EF920, pack("<I", 0x08477C81), pack("<I", 0x08000000 + CODE + 0x21)),
    ]:
        if data[at : at + len(old)] != old:
            raise ValueError(f"Base incorreta em {at:#x}")
        rom[at : at + len(new)] = new
    return bytes(rom)


def build(base, out):
    import migrar

    raw = migrar.pair(base)
    prior = json.loads((HERE.parent / "gen1-4-ciclismo/manifest.json").read_bytes())
    for ed, rom in raw.items():
        if sha256(rom).hexdigest() != prior[ed]["rom_sha256"]:
            raise ValueError(f"Base diferente do #307 em {ed}")
    with TemporaryDirectory() as temp:
        ref, folder, rebuilt = [Path(temp) / p for p in ("base", "porymap", "relido")]
        migrar.export(ref, raw)
        archive = base / migrar.ARCHIVE.name
        migrar.check_archive(ref, archive)
        with ZipFile(archive) as z:
            z.extractall(folder)
        game = migrar.Campaign(raw["Normal"])
        entries = {**EDITS, **run_path(str(HERE / "recifes.py"))["plan"](game)}
        edit(folder, game, entries)
        changes = migrar.differences(ref, folder)
        if len(changes) != 7:
            raise ValueError(changes)
        final = {ed: patch(rom, folder, entries) for ed, rom in raw.items()}
        migrar.export(rebuilt, final)
        if migrar.differences(rebuilt, folder):
            raise ValueError("Projeto e ROMs divergentes")
        migrar.save_pair(out, raw, final, changes, rebuilt)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
