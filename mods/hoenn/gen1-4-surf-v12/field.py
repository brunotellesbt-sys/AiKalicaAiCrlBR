"""Test actual Sea465 encounters and compare Darkrai's loaded palette with #200."""

import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "Aqui/provas-gen1-4/ia4/camaras"))
from interiores_teste import FIELD, OLD, Run, SAVE_FLAGS, campaign_maps, legacy, rows

sys.path.insert(0, str(ROOT / "Aqui/ia5-camaras-e-treino/lavender"))
from provas import BATTLE, Services, prepare


def chamber(core, parent, rom, ed, tmp):
    with ZipFile(OLD / (ed + ".zip")) as z:
        seed = tmp / "darkrai.sav"
        seed.write_bytes(z.read(ed + "-491.sav"))

    def palette(path):
        run = Run(core, path, seed, tmp, FIELD)
        try:
            assert run.location() == (97, 16) and run.position() == (15, 5)
            assert run.flag(SAVE_FLAGS[491]) and 1 not in run.visible()
            return bytes(core.read8(0x05000000 + i) for i in range(512))
        finally:
            core.stop()

    before = palette(parent)
    assert len(set(before)) > 32 and palette(rom) == before
    records = {row["national_dex"]: row for row in rows() if row["national_dex"] in SAVE_FLAGS}
    cart = campaign_maps(rom.read_bytes(), records.values())
    checks = legacy(core, rom, cart, records, ed, tmp)
    return dict(palette_sha256=sha256(before).hexdigest(), legacy=checks)


def encounter(core, rom, ed, folder, badges):
    seed = folder / "sea465.sav"
    seed.write_bytes(prepare(ed, "surf", "JourneyAtlasSea465", 19, 0))
    run = Run(core, rom, seed, folder, FIELD)
    try:
        assert run.location() == (95, 97) and run.position() == (19, 0)
        assert core.read8(0x02001560) & 8 and run.var(0x40DC) == 12
        svc = Services(run)
        # Set only the test copy's badge phase. Walk until the native Surf encounter.
        for i, flag in enumerate(start + j for start in (0xB5D, 0x1AB0) for j in range(8)):
            addr = core.read32(0x030052CC) + 0x1E30 + flag // 8
            bit = 1 << (flag % 8)
            core.write8(addr, (core.read8(addr) & ~bit) | (bit if i < badges else 0))
        assert svc.native(0x081799CC) == badges // 6
        direction = 16
        steps = 0
        for _ in range(1500):
            if core.read32(0x030067D8) == BATTLE:
                break
            if not run.unlocked():
                run.press(2, wait=30)
                continue
            x, y = run.position()
            assert 17 <= x <= 22 and y == 0
            if x == 17:
                direction = 16
            if x == 22:
                direction = 32
            for _ in range(40):
                core.frames(1, direction)
                if run.position() != (x, y):
                    steps += 1
                    break
            core.frames(10, 0)
        else:
            raise AssertionError("No Surf encounter in Sea465")
        core.frames(500, 0)
        dex = core.read16(0x02000460)
        x, y = run.position()
        assert dex == {5: 456, 12: 457}[badges] and ((1408 + x) // 8, (798 + y) // 8) == (178, 99)
        print(ed, badges, dex, (x, y), steps, flush=True)
        return dict(badges=badges, dex=dex, xy=[x, y], atlas=[178, 99], steps=steps)
    finally:
        core.stop()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parents", "games", "bridge", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    core = ctypes.CDLL(str(args.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    proof = {}
    for ed in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        rom = args.games / name
        parent = args.parents / name
        meta = json.loads((HERE / "manifest.json").read_bytes())[ed]
        assert sha256(rom.read_bytes()).hexdigest() == meta["rom_sha256"]
        assert sha256(parent.read_bytes()).hexdigest() == meta["parent_sha256"]
        with TemporaryDirectory() as td:
            tmp = Path(td)
            proof[ed] = dict(
                rom_sha256=meta["rom_sha256"],
                darkrai=chamber(core, parent, rom, ed, tmp),
                sea465=[encounter(core, rom, ed, tmp, n) for n in (5, 12)],
            )
    args.output.write_text(json.dumps(proof, indent=2) + "\n")
