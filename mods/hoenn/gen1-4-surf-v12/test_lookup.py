"""Call the actual ROM rescue and scenery functions for the full delta in mGBA."""

import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "Aqui/integracao-ia1-pos-166"))
from resgates_v11 import Run, FIELD, Services, VERSION
from lavender_campanha import BACKGROUND, Fields
from prepare_surf_pilots import AREAS, TARGETS


def scenery(rom):
    length = struct.unpack_from("<I", rom, 0x1A47D8)[0]
    runs = rom[BACKGROUND : BACKGROUND + length * 5]
    return {
        (mid, x, y) for mid, y, left, end in struct.iter_unpack("<HBBB", runs) for x in range(left, end)
    }


def check(ed, core, source, rom, tmp, code):
    old = source.read_bytes()
    data = rom.read_bytes()
    manifest = json.loads((HERE / "manifest.json").read_bytes())[ed]
    assert sha256(old).hexdigest() == manifest["parent_sha256"]
    assert sha256(data).hexdigest() == manifest["rom_sha256"]
    existing = scenery(old)
    new = scenery(data)
    assert existing <= new and len(new - existing) == 577
    view = Fields(data)
    prev = Fields(old)
    seed = HERE.parents[2] / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    run = Run(core, rom, seed, tmp, FIELD)
    svc = Services(run)
    try:
        addr = 0x0203B040
        for i, b in enumerate(code):
            core.write8(addr + i, b)
        core.write16(core.read32(0x030052CC) + VERSION, 11)
        assert run.var(0x40DC) == 11
        covered = {}
        kept = 0
        for case, areas in AREAS.items():
            dest, tx, ty = TARGETS[case]
            for suffix, count in areas.items():
                name = "JourneyAtlas" + suffix
                mid = view.identity[name]
                layout = view.layout(name)
                removed = 0
                for y in range(layout["height"]):
                    for x in range(layout["width"]):
                        if (mid, x, y) in existing or prev.word(name, x, y) & 0xC00:
                            continue
                        retired = bool(view.word(name, x, y) & 0xC00 or (mid, x, y) in new)
                        hit = svc.native(addr, *divmod(mid, 256), x | (y << 8))
                        assert hit == int(retired), (name, x, y, hit, retired)
                        if retired:
                            buf = bytes(core.read8(0x0203B0A0 + i) for i in range(18))
                            assert tuple(buf[2:4]) == divmod(view.identity[dest], 256)
                            assert struct.unpack_from("<hhBB", buf, 12) == (tx - x, ty - y, 2, 1)
                            removed += 1
                        else:
                            kept += 1
                assert removed == count, (name, removed, count)
                covered[name] = removed
        for mid, x, y in sorted(new - existing):
            assert svc.native(0x081A471D, mid, x, y) == 1, (mid, x, y)
        for name, x, y in TARGETS.values():
            assert svc.native(0x081A471D, view.identity[name], x, y) == 0
        print(ed, sum(covered.values()), kept, len(new - existing), flush=True)
        return dict(
            rom_sha256=manifest["rom_sha256"], removed=covered, retained=kept, scenery=len(new - existing)
        )
    finally:
        core.stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parents", "games", "bridge", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    core = ctypes.CDLL(str(args.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    proof = {}
    with TemporaryDirectory() as td:
        tmp = Path(td)
        subprocess.run(["arm-none-eabi-as", "-o", "probe.o", HERE / "test_lookup.s"], cwd=td, check=True)
        subprocess.run(
            ["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", "probe.o", "probe.bin"],
            cwd=td,
            check=True,
        )
        code = (tmp / "probe.bin").read_bytes()
        for ed in ("Normal", "Hard"):
            file = f"Pokemon-Journey-Gen1-4-{ed}.gba"
            proof[ed] = check(ed, core, args.parents / file, args.games / file, tmp, code)
    args.output.write_text(json.dumps(proof, indent=2) + "\n")


if __name__ == "__main__":
    main()
