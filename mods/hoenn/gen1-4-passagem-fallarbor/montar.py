"""Gen 1–4. Conectar a foz à Sea211 e preservar a passagem inferior."""

import json
import sys
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from shutil import copytree
from struct import pack, pack_into, unpack_from
from subprocess import check_output
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-surf-403/manifest.json"
transform = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))["transform"]
call = run_path(str(HERE.parent / "gen1-4-foz/hooks.py"))["call"]
CODE, END = 0x46DC60, 0x46E000
TABLE = 0x4F1E00
VIEW, LIMIT = TABLE + 132, 0x4F2000


def install(data, edition):
    return transform(data, edition, False, HERE)


def parent(data, edition):
    return transform(data, edition, True, HERE)


def hooks():
    with TemporaryDirectory() as folder:

        def arm(tool, *args):
            return check_output(["arm-none-eabi-" + tool, *args], cwd=folder)

        arm("as", HERE / "passagem.s", "-o", "entry.o")
        arm(
            "gcc",
            "-Os",
            "-mthumb",
            "-mcpu=arm7tdmi",
            "-ffreestanding",
            "-fno-jump-tables",
            "-c",
            HERE / "continuar.c",
            "-o",
            "view.o",
        )
        arm(
            "ld",
            "-e",
            "camera",
            f"-Ttext={CODE + 0x08000000:#x}",
            f"--section-start=.camera={VIEW + 0x08000000:#x}",
            "entry.o",
            "view.o",
            "-o",
            "view.elf",
        )
        arm("objcopy", "-O", "binary", "-j", ".text", "view.elf", "view.bin")
        arm("objcopy", "-O", "binary", "-j", ".camera", "view.elf", "camera.bin")
        addr = {
            name: int(p, 16) - 0x08000000
            for p, kind, name in (
                line.split() for line in arm("nm", "view.elf").decode().splitlines()
            )
            if kind == "T"
        }
        return (
            (Path(folder) / "view.bin").read_bytes(),
            addr,
            (Path(folder) / "camera.bin").read_bytes(),
        )


def project(game, folder):
    edit = run_path(str(HERE.parent / "gen1-4-atlas-oeste/terreno.py"))["edit"]
    terrain = run_path(str(HERE / "terreno.py"))
    result = {}
    for k, rows in terrain["maps"](game):
        w, h = len(rows[0]), len(rows)
        cells = [v for row in rows for v in row]
        blocks = edit(folder, game.names[k], w, h, cells)
        if blocks != pack(f"<{w * h}H", *cells):
            raise ValueError(f"Porymap divergiu em {k}")
        result[k] = w, h, blocks
    return result


def assemble(source, changes, binary):
    from campanha import Campaign, pointer

    game = Campaign(source)
    raw = bytearray(source)
    code, symbols, camera = binary

    def put(pos, before, after):
        if len(before) != len(after) or raw[pos : pos + len(before)] != before:
            raise ValueError(f"Reserva ocupada ou base divergente em {pos:#x}")
        raw[pos : pos + len(after)] = after

    for k, (w, h, blocks) in changes.items():
        layout = game.layouts[game.lids[k]]
        addr = pointer(raw, layout + 12)
        old = game.layout(game.lids[k])[1]
        if len(blocks) > len(old) or list(game.lids.values()).count(game.lids[k]) != 1:
            raise ValueError(f"Rever capacidade ou layout compartilhado em {k}")
        pack_into("<II", raw, layout, w, h)
        put(addr, old, blocks.ljust(len(old), b"\0"))
    # Acrescentar um par recíproco. Não deslocar nenhuma conexão antiga.
    for k, extra, dest in [
        ((96, 7), (3, -9, 95, 67), TABLE),
        ((95, 67), (4, 9, 96, 7), TABLE + 60),
    ]:
        conn = pointer(raw, game.headers[k] + 12)
        count = unpack_from("<I", raw, conn)[0]
        if count != 2:
            raise ValueError(f"Conexões inesperadas em {k}")
        start = pointer(raw, conn + 4)
        rows = raw[start : start + 24] + pack("<IiBBxx", *extra)
        put(dest, bytes(36), rows)
        pack_into("<II", raw, conn, 3, 0x08000000 + dest)
    # A balsa é um objeto de Cinnabar. A Sea182 já traz a sua vista
    # local, mas ao entrar na Sea160 faltava o mesmo casco a (-1,-1).
    anchor = pointer(raw, game.headers[91, 82] + 4)
    obj = pointer(raw, anchor + 4)
    boat = bytearray(raw[obj : obj + 24])
    if unpack_from("<hh", boat, 4) != (7, -2):
        raise ValueError("Balsa de Cinnabar foi movida")
    pack_into("<hh", boat, 4, -1, -1)
    put(TABLE + 36, bytes(24), boat)
    actor = pack(
        "<18H",
        1,
        0,
        344,
        9,
        0x0806,
        0x1025,
        6,
        6,
        6,
        6,
        6,
        6,
        0x33,
        0,
        255,
        0x1515,
        3,
        0x7F00,
    )
    put(TABLE + 96, bytes(36), actor)
    events = pointer(raw, game.headers[91, 60] + 4)
    put(events, bytes(8), pack("<II", 1, 0x08000000 + TABLE + 36))
    if CODE + len(code) > END or VIEW + len(camera) > LIMIT:
        raise ValueError("Código excede a reserva")
    put(CODE, bytes(len(code)), code)
    put(VIEW, bytes(len(camera)), camera)
    put(0x151786, call(0x46E8C8, 0x151786), call(symbols["camera"], 0x151786))
    put(0x51EE28, pack("<I", 0x0851AF81), pack("<I", 0x08000001 + symbols["resume"]))
    return bytes(raw)


def build(base, out):
    sys.path[:0] = [str(ROOT / "tools" / n) for n in ("porymap", "hoenn")]
    import migrar

    raw = migrar.pair(base)
    expected = json.loads(BASE.read_bytes())
    if any(
        sha256(data).hexdigest() != expected[ed]["rom_sha256"]
        for ed, data in raw.items()
    ):
        raise ValueError("Usar o par de Surf do #404")
    game, _ = migrar.common(raw)
    binary = hooks()
    with TemporaryDirectory() as tmp:
        before, after = [Path(tmp) / n for n in ("base", "final")]
        migrar.export(before, raw)
        migrar.check_archive(before, base / migrar.ARCHIVE.name)
        changes = project(game, copytree(before, Path(tmp) / "editor"))
        final = {ed: assemble(data, changes, binary) for ed, data in raw.items()}
        migrar.export(after, final)
        migrar.save_pair(out, raw, final, migrar.differences(before, after), after)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
