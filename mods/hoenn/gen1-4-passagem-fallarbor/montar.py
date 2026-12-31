"""Gen 1–4. Desviar a foz para a ligação existente ao norte de Fallarbor."""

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
BASE = HERE.parent / "gen1-4-mordida/manifest.json"
transform = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))["transform"]
call = run_path(str(HERE.parent / "gen1-4-foz/hooks.py"))["call"]
CODE, END = 0x46DC60, 0x46E000
TABLE = 0x4F1E00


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
            "entry.o",
            "view.o",
            "-o",
            "view.elf",
        )
        arm("objcopy", "-O", "binary", "-j", ".text", "view.elf", "view.bin")
        addr = {
            name: int(p, 16) - 0x08000000
            for p, kind, name in (
                line.split() for line in arm("nm", "view.elf").decode().splitlines()
            )
            if kind == "T"
        }
        return (Path(folder) / "view.bin").read_bytes(), addr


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
    code, symbols = binary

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
    # Dê uma entrada e uma saída a cada sala. Na Sea202 há espaço para
    # as ligações originais e uma terceira, sem alterar as dos vizinhos.
    links = {
        (96, 7): [(4, -8, 0, 29), (2, 10, 96, 8)],
        (96, 8): [(1, -10, 96, 7), (2, -1, 92, 2)],
        (92, 2): [(3, 0, 92, 1), (4, 0, 92, 3), (1, 1, 96, 8)],
        (92, 69): [(3, 1, 92, 71), (2, -25, 92, 53), (4, -31, 0, 30)],
    }
    for k, extra in [((0, 19), (3, 59, 94, 16)), ((94, 16), (4, -59, 0, 19))]:
        conn = pointer(raw, game.headers[k] + 12)
        dest = pointer(raw, conn + 4)
        links[k] = [
            unpack_from("<IiBB", raw, dest + 12 * i)
            for i in range(unpack_from("<I", raw, conn)[0])
        ] + [extra]
    tables = {(92, 2): TABLE, (0, 19): TABLE + 60, (94, 16): TABLE + 120}
    for key, entries in links.items():
        conn = pointer(raw, game.headers[key] + 12)
        count = unpack_from("<I", raw, conn)[0]
        dest = pointer(raw, conn + 4)
        rows = b"".join(pack("<IiBBxx", *e) for e in entries)
        if len(entries) > count:
            dest = tables[key]
            put(dest, bytes(len(rows)), rows)
        else:
            raw[dest : dest + len(rows)] = rows
        pack_into("<II", raw, conn, len(entries), 0x08000000 + dest)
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
    put(TABLE + 168, bytes(36), actor)
    events = pointer(raw, game.headers[91, 60] + 4)
    put(events, bytes(8), pack("<II", 1, 0x08000000 + TABLE + 36))
    if CODE + len(code) > END:
        raise ValueError("Código excede a reserva")
    put(CODE, bytes(len(code)), code)
    for site, previous, name in [
        (0x151786, 0x46E8C8, "camera"),
        (0x46E010, 0x4EBD00, "gps"),
    ]:
        # O novo destino do GPS precede a chamada Thumb.
        delta = symbols[name] - site - 4
        if not -0x400000 <= delta < 0x400000 or delta % 2:
            raise ValueError(name)
        put(
            site,
            call(previous, site),
            pack(
                "<HH", 0xF000 | ((delta >> 12) & 2047), 0xF800 | ((delta >> 1) & 2047)
            ),
        )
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
        raise ValueError("Usar o par da pesca após o #400")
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
