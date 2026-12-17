"""Montar o par Gen 1–4 da foz sobre o estojo de insígnias do #263."""

import argparse
import json
import subprocess
import sys
from pathlib import Path
from runpy import run_path
from struct import pack, unpack_from
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools/hoenn"))
from build_gen1_4_good_rod import address, apply, bps, map_header, pointer, sha

F = run_path(str(HERE / "foz.py"))
H = run_path(str(HERE / "hooks.py"))
call = H["call"]
PARENT = json.loads((HERE.parent / "gen1-4-estojo/manifest.json").read_bytes())
DATA = 0x9E6FE8


def gps():
    with TemporaryDirectory() as folder:
        obj = Path(folder) / "gps.o"
        out = obj.with_suffix(".bin")
        subprocess.run(["arm-none-eabi-as", HERE / "gps.s", "-o", obj], check=True)
        subprocess.run(
            ["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", obj, out],
            check=True,
        )
        return out.read_bytes()


def patch(source, edition):
    if not __debug__ or sha(source) != PARENT[edition]["rom_sha256"]:
        raise ValueError("Use o par do #263")
    result = bytearray(source)
    ranges = []

    def setat(pos, old, data):
        end = pos + len(data)
        if (
            len(old) != len(data)
            or source[pos:end] != old
            or any(a < end and pos < b for a, b in ranges)
        ):
            raise ValueError(hex(pos))
        ranges.append((pos, end))
        result[pos:end] = data

    def ref(pos, old, new):
        setat(pos, address(old), address(new))

    def u16(pos, old, new):
        setat(pos, pack("<H", old), pack("<H", new))

    def store(pos, data, end):
        if pos < DATA or pos + len(data) > end:
            raise ValueError(hex(pos))
        offset = 0x4E24C8 + pos - DATA
        setat(pos, source[offset : offset + len(data)], data)
        return pos

    # Tabela realocada por Moon-Dream. Preservar as referências ativas e
    # deixar sem uso a lacuna com dois valores que parecem ponteiros.
    for pos, delta in [
        (0x17AA0C, 0),
        (0x17ADFC, 0),
        (0x17AEE8, 0),
        (0x17AF5C, 0),
        (0x17AF68, 2),
        (0x17B17C, 4),
    ]:
        assert pointer(source, pos) == 0x4E24C8 + delta
    if source[DATA:0x9EA918] != source[0x4E24C8 : 0x4E24C8 + 0x3930]:
        raise ValueError("A tabela substituída pela praia lunar mudou")
    full, channel = F["terrain"]()
    assert len(full) == 63 * 32 and len(channel) == 7 * 31
    store(DATA, pack("<2233H", *(full + channel)), 0x9E81A0)
    at = 0x9E8700

    def add(data):
        nonlocal at
        pos = at
        at += (len(data) + 3) & ~3
        return store(pos, data, 0x9E8B00)

    def links(rows):
        refpos = add(b"".join(pack("<IiBBxx", *row) for row in rows))
        return add(pack("<I", len(rows)) + address(refpos))

    river = map_header(source, 29)
    sea = map_header(source, 0x5C45)
    sea_layout = pointer(source, sea)
    shore = pointer(source, river)
    assert source[sea_layout + 16 : sea_layout + 24] == source[shore + 16 : shore + 24]
    border = add(pack("<4H", *([0x1170] * 4)))
    empty = add(bytes(20))
    layouts = []
    rooms = []
    for i, connections in enumerate(
        [[(4, -8, 0, 29), (1, 16, 96, 8)], [(2, -16, 96, 7), (1, -1, 92, 69)]]
    ):
        w, h = F["ROOMS"][i][2:]
        layout = add(
            pack("<II", w, h)
            + address(border)
            + address(DATA + (4032 if i else 0))
            + source[shore + 16 : shore + 28]
        )
        layouts.append(layout)
        rooms.append(
            add(
                address(layout)
                + address(empty)
                + source[sea + 8 : sea + 12]
                + address(links(connections))
                + source[river + 16 : river + 18]
                + pack("<H", 1834 + i)
                + source[river + 20 : river + 28]
            )
        )
    original = pointer(source, 0x9B5EC)
    assert original == 0x4DD74C
    table = store(
        0x9E8B00,
        source[original : original + 1833 * 4] + b"".join(map(address, layouts)),
        0x9EA918,
    )
    for pos in (0x9B5EC, 0x1A546C, 0x1A6694, 0x1A6D70, 0x1A8190):
        ref(pos, original, table)
    bank = 0x1516C90 + 96 * 4
    former = pointer(source, bank)
    ref(bank, former, add(source[former : former + 28] + b"".join(map(address, rooms))))
    for head, new in [(river, (3, 8, 96, 7)), (sea, (2, 1, 96, 8))]:
        old = pointer(source, head + 12)
        count = unpack_from("<I", source, old)[0]
        begin = pointer(source, old + 4)
        rows = [unpack_from("<IiBB", source, begin + 12 * i) for i in range(count)]
        ref(head + 12, old, links(rows + [new]))
    for y in (17, 18):
        u16(pointer(source, shore + 12) + 80 * y, 0x15F9, 0x1170)
    for x in range(2, 6):
        u16(pointer(source, sea_layout + 12) + 2 * x, 0x15F9, 0x1170)
    # A queda fica sobre o ponto costeiro, a água da saída no primeiro azul.
    for y in (16, 17, 18):
        u16(
            0x94901E + 80 * y,
            0x4C11 if y == 16 else 0x4C10,
            0x4C10 if y == 16 else 0x4D10,
        )
    owner = pointer(source, 0x89F928)
    assert owner == 0x4E24A4
    ref(0x89F928, owner, add(source[owner : owner + 14] + pack("<HH", 30, 30)))
    setat(0x89F92C, pack("<I", 7), pack("<I", 9))
    refresh = H["compile_hook"](DATA)
    marker = gps()
    assert 0 < len(refresh) <= 0x200 and 0 < len(marker) <= 0x100
    setat(0x4F3900, bytes(len(refresh)), refresh)
    setat(0x151292, call(0x4F3700), call(0x4F3900))
    setat(0x4F3B00, bytes(len(marker)), marker)
    setat(0x17AF96, bytes.fromhex("2b88073b"), call(0x4F3B00, 0x17AF96))
    return bytes(result), ranges


def checked(source, ed, reverse):
    row = json.loads((HERE / "manifest.json").read_bytes())[ed]
    before, after = (
        ("rom_sha256", "parent_sha256") if reverse else ("parent_sha256", "rom_sha256")
    )
    name = ed + ("-volta" if reverse else "")
    code = (HERE / (name + ".bps")).read_bytes()
    if sha(source) != row[before] or sha(code) != row[name + "_sha256"]:
        raise ValueError("Base ou patch incorreto")
    out = apply(code, source)
    if sha(out) != row[after] or len(out) != len(source):
        raise ValueError("Montagem divergente")
    return out


def install(source, ed):
    return checked(source, ed, False)


def parent(source, ed):
    return checked(source, ed, True)


def build(base, out):
    out.mkdir(exist_ok=True, parents=True)
    manifest = {}
    for ed in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        source = (base / name).read_bytes()
        target, spans = patch(source, ed)
        entry = {"parent_sha256": sha(source), "rom_sha256": sha(target)}
        for a, b, k in [(source, target, ed), (target, source, ed + "-volta")]:
            delta = bps(a, b)
            assert apply(delta, a) == b
            entry[k + "_sha256"] = sha(delta)
            (out / (k + ".bps")).write_bytes(delta)
        entry["writes"] = [[hex(x), hex(y)] for x, y in sorted(spans)]
        manifest[ed] = entry
        (out / name).write_bytes(target)
        print(ed, sha(target), flush=True)
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("out", type=Path)
    opts = parser.parse_args()
    if not __debug__ or opts.base.resolve() == opts.out.resolve():
        raise ValueError("Use pastas diferentes e Python sem -O")
    build(opts.base, opts.out)
