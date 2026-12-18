"""Sorteios da própria ROM no mGBA. A localização e as insígnias são preparadas em RAM."""

from pathlib import Path
import ctypes, json, sys
from tempfile import TemporaryDirectory
from collections import Counter
from montar import ROOT, parse, locations, owner, stages, sha256

sys.path.insert(0, str(ROOT / "mods/hoenn/gen1-4-dewford-ivs"))
from test_services import Services, Run, FIELD


def check(lib, base, ed, output):
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    source = base / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    data = source.read_bytes()
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    plan = parse()
    names = locations()
    report = dict(rom=sha256(data).hexdigest(), areas={}, fases=[])
    with TemporaryDirectory() as tmp:
        game = Run(c, source, seed, Path(tmp), FIELD)
        try:
            native = Services(game).native
            addr = c.read32(0x030052CC)
            assert addr > 0
            for badges in (0, 6, 12):
                for bank in (0xB5D, 0x1AB0):
                    for i in range(8):
                        flag = bank + i
                        at = addr + 0x1E30 + flag // 8
                        bit = 1 << (flag % 8)
                        c.write8(at, (c.read8(at) & ~bit) | (bit if i < badges // 2 else 0))
                phase = native(0x081799CC)
                assert phase == badges // 6
                sample = {}
                for key, methods in plan.items():
                    group, num = divmod(key, 256)
                    c.write8(addr + 4, group)
                    c.write8(addr + 5, num)
                    assert native(0x08171074, key) == key
                    rolls = {}
                    for area, row in methods.items():
                        expected = set.union(*(set.union(*stages(data, n)) for n in row))
                        assert native(0x08179D3C, area), (key, area)
                        count = 32 if key in (16, 17, 19, 29, 0x2513, 0x2525, 0x2538) else 3
                        freq = Counter(native(0x08179A78, 1, area) for _ in range(count))
                        assert freq.keys() <= expected, (key, area, phase, freq, expected)
                        for n in freq:
                            assert native(0x081755C4, group, num, n), (key, area, n)
                            if area:
                                assert native(0x081799F4, n), (key, area, n)
                        rolls[area] = freq
                    sample[key] = rolls
                report["fases"].append(sample)
                print(ed, phase, len(sample), flush=True)
            for key in names:
                target = owner(data, key)
                if key == target or target not in plan:
                    continue
                assert native(0x08171074, key) == target
                report["areas"][key] = target
        finally:
            c.stop()
    output.write_text(json.dumps(report, sort_keys=True) + "\n")


if __name__ == "__main__":
    check(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], Path(sys.argv[4]))
