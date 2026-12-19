"""Iniciar no evento do laboratório com uma cópia da bateria de teste."""

import ctypes
import json
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "mods/hoenn/porygon-prayer"))
from provar import FireRun as Run
from test_native import CONTEXT

CASES = {
    "Pallet": ((38, 3), (7, 4), 0x083525B4, 0x4155),
    "Littleroot": ((1, 4), (6, 5), 0x082B39D8, 0x4084),
}


def exam(lib, roms, proof, ed, case, previous):
    core = ctypes.CDLL(str(lib.resolve()))
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    src = proof / ed / "inicial.sav"
    rom = roms / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    place, pos, entry, var = CASES[case]
    with TemporaryDirectory() as t:
        g = Run(core, rom.resolve(), src, Path(t), 0x081A7A31)
        try:
            base = core.read32(0x030052CC)
            mask = core.read16(core.read32(0x030052D0) + 0xB4)
            pocket = range(base + 0xF10, base + 0x1090, 4)

            def rods():
                return [core.read16(p + 2) ^ mask for p in pocket if core.read16(p) == 710]

            assert rods() == [1]
            if not previous:
                for p in pocket:
                    if core.read16(p) == 710:
                        core.write16(p, 0)
                        core.write16(p + 2, mask)
                for flag in (0xE3, 0x1173):
                    at = base + 0x1E30 + flag // 8
                    core.write8(at, core.read8(at) & ~(1 << (flag % 8)))

            # Situar o teste depois da escolha do inicial, antes de o rival
            # escolher ou de Birch enviar o treinador à Rota 103.
            def varset(v, n):
                core.write16(base + 0x2198 + 2 * (v - 0x4000), n)

            varset(0x40F7, 1 if case == "Pallet" else 17)
            varset(0x40FD, 1 if case == "Pallet" else 0)
            g.warp(place, *pos)
            base = core.read32(0x030052CC)
            mask = core.read16(core.read32(0x030052D0) + 0xB4)
            pocket = range(base + 0xF10, base + 0x1090, 4)
            varset(var, 2)
            varset(0x4001, 0)
            varset(0x4003, 4)
            varset(0x4004, 6)
            before = rods()
            core.write32(CONTEXT, 0x100)
            core.write32(CONTEXT + 8, entry)
            core.write8(CONTEXT - 4, 1)
            core.write8(CONTEXT - 3, 0)
            core.frames(60, 0)
            route = []
            for i in range(32):
                route.append([hex(core.read32(CONTEXT + 8)), rods(), g.var(var)])
                if g.unlocked():
                    break
                g.press(1, 2, 60)
            print(ed, case, previous, route, flush=True)
            assert before == ([1] if previous else [])
            assert g.unlocked() and g.var(var) == 3 and rods() == before
            assert bool(g.flag(0xE3)) == bool(g.flag(0x1173)) == previous
            home, x, y = ((38, 0), 2, 4) if case == "Pallet" else ((1, 0), 2, 6)
            g.warp(home, x, y + 1)
            base = core.read32(0x030052CC)
            mask = core.read16(core.read32(0x030052D0) + 0xB4)
            pocket = range(base + 0xF10, base + 0x1090, 4)
            print("home", home, g.position(), g.visible(), flush=True)
            assert (2 if case == "Pallet" else 1) in g.visible()
            from PIL import Image

            talks = []
            for talk in range(2):
                g.press(64, 2, 16)
                g.press(1, 2, 60)
                trace = []
                for i in range(45):
                    if g.unlocked():
                        break
                    trace.append([hex(core.read32(CONTEXT + 8)), rods()])
                    if not previous and not talk and i < 4:
                        pixels = ctypes.string_at(core.image(), 240 * 160 * 4)
                        Image.frombytes("RGBA", (240, 160), pixels).convert("RGB").save(
                            proof / ed / f"{case}-familia-{i}.png"
                        )
                    g.press(1, 2, 60)
                print(talk, trace, rods(), flush=True)
                assert trace and g.unlocked() and rods() == [1]
                assert g.flag(0xE3) and g.flag(0x1173)
                talks.append(trace)
            return dict(
                rom=sha256(rom.read_bytes()).hexdigest(),
                seed=sha256(src.read_bytes()).hexdigest(),
                map=place,
                entry=hex(entry),
                before=before,
                trace=route,
                home=home,
                talks=talks,
            )
        finally:
            core.stop()


if __name__ == "__main__":
    lib, roms, proof = map(Path, sys.argv[1:4])
    ed = sys.argv[4]
    result = {case: [exam(lib, roms, proof, ed, case, prev) for prev in (False, True)] for case in CASES}
    (proof / ed / "laboratorios.json").write_text(json.dumps(result, indent=2) + "\n")
