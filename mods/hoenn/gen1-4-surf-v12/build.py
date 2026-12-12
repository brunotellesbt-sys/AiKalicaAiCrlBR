"""Rebuild the Gen 1–4 Surf pilots from the distributed #200 campaign."""

import argparse
from collections import defaultdict
import gzip
from hashlib import sha256
import json
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "Aqui/integracao-ia1-pos-166"))
from lavender_campanha import BACKGROUND, BASE, Fields, GEOMETRY, LOADERS, MOVES, pointer
from atlas_surf_geometry import rasterize
from atlas_surf_route_borders import _runs
from atlas_surf_truth import ART_ARRAYS, array_values, decode_atlas, reference_blue_pixels
from build_gen1_4_good_rod import apply, bps
from prepare_atlas_route_pruning import edit_atlas
from prepare_surf_pilots import AREAS, PILOTS, TARGETS

PAGES = HERE.parent / "gen1-4-area-paginas"
PILOT_EVIDENCE = ROOT / "Aqui/provas-gen1-4/ia3/pilotos/provas.zip"
REMOVED = set.union(*PILOTS.values())
AREA = slice(0x90495C, 0x9098B4)
LOOKUP = 0x1A47D8
BANK = 0x1FFE450  # retired tiles, after the #188 rescue code and its 221 rows


def sha(data):
    return sha256(data).hexdigest()


def paged(rom, edition):
    row = json.loads((PAGES / "manifest.json").read_bytes())[edition]
    patch = (PAGES / f"{edition}.bps").read_bytes()
    if sha(rom) != row["parent_sha256"] or sha(patch) != row["bps_sha256"]:
        raise ValueError(f"Unexpected #200 cartridge or #202 BPS for {edition}")
    data = apply(patch, rom)
    assert sha(data) == row["rom_sha256"] and sha(data[AREA]) == row["locations_sha256"]
    return data


def chart(rom, output, proof, destination):
    # Keep the campaign's existing loaders for Start and Pokédex, including both detail copies.
    positions = {
        "sWorldTiles": (0x915CB8,),
        "sWorldTilemap": (0x9EA918,),
        "sWorldPalette": (0x9048B4, 0x9187F8),
        "sWorldDetailPixels": (0x9098B4, 0x9DABE8),
    }
    header = []
    formats = {}
    for name in ART_ARRAYS:
        ref = proof["v11"]["blocks"][name]
        for at in positions[name]:
            raw = rom[at : at + ref["size"]]
            assert sha(raw) == ref["sha256"], (name, hex(at))
        fmt = formats[name] = "<H" if name in ("sWorldPalette", "sWorldTilemap") else "<B"
        header.append(name + "[] = {" + ",".join(str(v) for (v,) in struct.iter_unpack(fmt, raw)) + "}")
    header = "\n".join(header)
    before = decode_atlas(header)
    assert before.blue_pixels == reference_blue_pixels(HERE.parent / "lavender-coast-cut/mapa.png")
    new, hashes = edit_atlas(header, REMOVED)
    after = decode_atlas(new)
    assert after.blue_pixels == before.blue_pixels - REMOVED
    for name in ART_ARRAYS:
        values = array_values(new, name)
        raw = struct.pack("<" + str(len(values)) + formats[name][-1], *values)
        assert sha(raw) == proof["v12"]["blocks"][name]["sha256"] == hashes[name]
        for at in positions[name]:
            output[at : at + len(raw)] = raw
    size = proof["v12"]["blocks"]["sWorldTiles"]["size"]
    assert size == 9344 and positions["sWorldTiles"][0] + size <= 0x9187B8
    for loader, length in zip(LOADERS, (0x179FC4, 0x17A2EC, 0x17A75E, 0x17ABFA), strict=True):
        assert (
            pointer(rom, loader) == positions["sWorldTiles"][0] and rom[length : length + 2] == b"\x90\x22"
        )
        output[length] = size // 64
    # Publish the native tilemap at the same integer scale as the previous chart.
    palette = [
        tuple(((color >> shift) & 31) * 255 // 31 for shift in (0, 5, 10)) for color in after.palette
    ]
    image = Image.new("RGB", (after.width, after.height))
    image.putdata([palette[i] for i in after.indices])
    image.resize((after.width * 5, after.height * 5), Image.Resampling.NEAREST).save(destination)
    assert reference_blue_pixels(destination) == after.blue_pixels
    return before.blue_pixels


def terrain(view, output, proof, pixels):
    rom = view.rom
    count, mid, table = struct.unpack_from("<III", rom, LOOKUP)
    assert count == 5572 and table == BASE + BACKGROUND
    old = rom[BACKGROUND : BACKGROUND + count * 5]
    assert mid == struct.unpack_from("<H", old, (count // 2) * 5)[0]
    scenery = set()
    for ident, y, left, end in struct.iter_unpack("<HBBB", old):
        name = view.names[divmod(ident, 256)]
        scenery.update((name, x, y) for x in range(left, end))
    plan = json.loads(gzip.decompress(GEOMETRY.read_bytes()))
    bounds = dict(scale=plan["scale"], corridor_width=plan["corridor_width"])
    physical = rasterize(pixels, **bounds) - rasterize(pixels - REMOVED, **bounds)
    cut = set()
    for row in plan["chunks"]:
        ox, oy = row["origin"]
        for x, y in physical:
            if ox <= x < ox + row["width"] and oy <= y < oy + row["height"]:
                cut.add((row["name"], x - ox, y - oy))
    assert len(physical) == len(cut) == 540 and not cut & scenery
    spans = []
    banks = {}
    for case, maps in AREAS.items():
        for short, size in sorted(maps.items()):
            name = "JourneyAtlas" + short
            points = {(x, y) for n, x, y in cut if n == name}
            assert len(points) == size, (name, len(points))
            spans.extend((name, y, a, b, TARGETS[case]) for y, a, b in _runs(points))
            banks[name] = (
                (0x1170, 0x15F9) if short in ("Sea124", "Sea144", "Sea243", "Sea244") else (0x112B, 0x1643)
            )
    assert len(spans) == 48 and sum(end - left for _, _, left, end, _ in spans) == 540
    edge = {
        p
        for point in cut
        for p in view.neighbors(point)
        if p[0] in banks and view.word(*p) == banks[p[0]][1]
    }
    extra = set()
    for p in cut | edge:
        water, reef = banks[p[0]]
        assert p not in cut or view.word(*p) == water, (p, hex(view.word(*p)))
        live = any(
            n not in cut and n not in scenery and not view.word(*n) & 0xC00 for n in view.neighbors(p)
        )
        struct.pack_into("<H", output, view.cell_offset(*p), reef if live else water)
        if not live:
            extra.add(p)
    for name in banks:
        ref = proof["v11"]["blocks"][name]
        at = view.grids[name]
        block = slice(at, at + ref["size"])
        assert sha(rom[block]) == ref["sha256"]
        assert sha(output[block]) == proof["v12"]["blocks"][name]["sha256"], name
    assert len(extra) == 577

    def runs(points):
        by_map = defaultdict(set)
        for n, x, y in points:
            by_map[view.identity[n]].add((x, y))
        return sorted((mid, y, a, b) for mid, coords in by_map.items() for y, a, b in _runs(coords))

    # The extra 24 rows would cross the start of Darkrai's private palette.
    # Retire its old address only after checking the unique secondary tileset pointer.
    palette, slot, new = 0x1FF8D00, 0x1FF8F50, BANK + 0x800
    assert pointer(rom, slot) == palette and rom.count(struct.pack("<I", BASE + palette)) == 1
    assert rom[BACKGROUND + len(old) : palette] == b"\xff" * 44
    output[new : new + 512] = rom[palette : palette + 512]
    struct.pack_into("<I", output, slot, BASE + new)
    assert b"".join(struct.pack("<HBBB", *row) for row in runs(scenery)) == old
    rows = runs(scenery | extra)
    assert len(rows) == 5596 and len(extra - scenery) == 577
    data = b"".join(struct.pack("<HBBB", *row) for row in rows)
    assert BACKGROUND + len(data) <= palette + 512
    output[BACKGROUND : BACKGROUND + len(data)] = data
    struct.pack_into("<II", output, LOOKUP, len(rows), rows[len(rows) // 2][0])
    assert output[pointer(output, slot) : pointer(output, slot) + 512] == rom[palette : palette + 512]
    return spans


def migration(view, output, spans):
    rom = view.rom
    previous = set(struct.iter_unpack("<4xHBB4x", rom[MOVES : MOVES + 1585 * 12]))
    occupied = set()
    for mid, y, left, end, x, ty, g, n in struct.iter_unpack(
        "<HBBBxBBBB", rom[0x1FFDB50 : 0x1FFDB50 + 221 * 10]
    ):
        previous.add(((g << 8) | n, x, ty))
        occupied.update((mid, k, y) for k in range(left, end))
    rows = bytearray()
    covered = set()
    for name, y, left, end, (dest, tx, ty) in spans:
        mid = view.identity[name]
        new = view.identity[dest]
        assert struct.unpack_from("<H", output, view.cell_offset(dest, tx, ty))[0] in (0x112B, 0x1170)
        covered.update((mid, x, y) for x in range(left, end))
        rows.extend(struct.pack("<HBBBxBBBB", mid, y, left, end, tx, ty, *divmod(new, 256)))
    assert len(covered) == 540 and not covered & (previous | occupied)
    with TemporaryDirectory() as temp:
        root = Path(temp)
        (root / "rows.bin").write_bytes(rows)
        subprocess.run(["arm-none-eabi-as", "-o", "surf.o", HERE / "surf.s"], cwd=temp, check=True)
        subprocess.run(
            ["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", "surf.o", "surf.bin"],
            cwd=temp,
            check=True,
        )
        code = (root / "surf.bin").read_bytes()
    assert code[0xA0 : 0xA0 + len(rows)] == rows and len(code) <= 0x800
    output[BANK : BANK + len(code)] = code
    for pos, old, new in (
        (0x187F80, "51daff09", struct.pack("<I", BASE + BANK + 1)),
        (0x18947C, "d1daff09", struct.pack("<I", BASE + BANK + 0x81)),
        (0x188D38, "0a28", b"\x0b\x28"),
        (0x189030, "0b21", b"\x0c\x21"),
        (0x1A2A64, "0b21", b"\x0c\x21"),
    ):
        assert rom[pos : pos + len(new)] == bytes.fromhex(old)
        output[pos : pos + len(new)] = new
    return sha(rows)


def habitat(rom, output):
    # Change only the two Sea465 x coordinates in the campaign's own table.
    entry = struct.Struct("<HHBBBB")
    offsets = []
    for n in (456, 457):
        (i,) = [
            i for i, row in enumerate(entry.iter_unpack(rom[AREA])) if row == (n, 24417, 176, 99, 0, 4)
        ]
        offset = AREA.start + i * entry.size + 4
        output[offset] = 178
        offsets.append(offset)
    assert sum(a != b for a, b in zip(rom[AREA], output[AREA], strict=True)) == 2
    return offsets


def build(parent, edition, destination):
    rom = paged(parent, edition)
    with ZipFile(PILOT_EVIDENCE) as archive:
        proof = json.loads(archive.read(f"{edition}/percurso.json"))
    # This slice is part of the obsolete #161 tile allocation. Check it
    # against its source before using any bytes for code or the palette.
    approved = json.loads((HERE.parent / "atlas-approved-routes/validation.json").read_bytes())
    ref = approved["builds"]["4"]["blocks"]["sWorldTiles"]
    donor = (ROOT / "roms/atlas-ABE-HJK" / f"Pokemon-Journey-Gen1-4-{edition}.gba").read_bytes()
    tiles = donor[ref["offset"] : ref["offset"] + ref["size"]]
    assert sha(tiles) == ref["sha256"]
    assert rom[BANK : BANK + 0xA00] == tiles[0xA00:0x1400]
    output = bytearray(rom)
    pixels = chart(rom, output, proof, destination)
    view = Fields(rom)
    spans = terrain(view, output, proof, pixels)
    rescue = migration(view, output, spans)
    offsets = habitat(rom, output)
    assert len(output) == len(parent)
    return bytes(output), dict(
        parent_sha256=sha(parent),
        pages_sha256=sha(rom),
        rom_sha256=sha(output),
        chart_sha256=sha(destination.read_bytes()),
        migration_sha256=rescue,
        area_offsets=offsets,
        area_sha256=sha(output[AREA]),
    )


def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("games", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    assert args.out.resolve() not in (args.games.resolve(), HERE)
    manifest = {}
    for edition in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{edition}.gba"
        parent = (args.games / name).read_bytes()
        result, row = build(parent, edition, args.out / "mapa.png")
        delta = bps(parent, result)
        assert apply(delta, parent) == result
        (args.out / name).write_bytes(result)
        (args.out / f"{edition}.bps").write_bytes(delta)
        manifest[edition] = dict(row, patch=f"{edition}.bps", patch_sha256=sha(delta))
        print(edition, sha(result), len(delta), flush=True)
    assert manifest["Normal"]["chart_sha256"] == manifest["Hard"]["chart_sha256"]
    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
