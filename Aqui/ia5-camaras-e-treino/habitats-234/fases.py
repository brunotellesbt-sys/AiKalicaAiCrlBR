"""Probe native habitat lookups and family choices independently of player access."""

import argparse
from pathlib import Path
import json
import tempfile
from collections import Counter

from area_234 import bridge, digest, game, TARGETS, locations, AREA
from trechos import CONTROLS, COAST
from provas import FIELD, Run, Services


def lookup(c, rom, save, lunar, coast=False):
    raw = rom.read_bytes()
    rows = locations(raw[AREA])
    log = {"rom": digest(raw), "save": digest(save.read_bytes()), "mapas": {}}
    with tempfile.TemporaryDirectory() as tmp:
        run = Run(c, rom, save, Path(tmp), FIELD)
        try:
            svc = Services(run)
            native = svc.native
            addr = c.read32(0x030052CC)
            targets = COAST if coast else (0x6006,) if lunar else TARGETS + CONTROLS
            for mid in targets:
                group, num = divmod(mid, 256)
                # Like validate_atlas_edition_rules_native.py, isolate the selection routine.
                # Never save or use this altered location as evidence of movement.
                c.write8(addr + 4, group)
                c.write8(addr + 5, num)
                owner = native(0x08171074, mid)
                result = dict(dono=owner, habitat=[], fases=[])
                log["mapas"][str(mid)] = result
                for species, points in rows.items():
                    if any(point[0] == mid for point in points):
                        assert native(0x081755C4, group, num, species), (mid, species)
                        result["habitat"].append(species)
                for phase, badges in enumerate((0, 6, 12)):
                    for bank in (0xB5D, 0x1AB0):
                        for i in range(8):
                            flag = bank + i
                            at = addr + 0x1E30 + flag // 8
                            bit = 1 << (flag % 8)
                            c.write8(at, (c.read8(at) & ~bit) | (bit if i < badges // 2 else 0))
                    assert native(0x081799CC) == phase
                    samples = {}
                    result["fases"].append(samples)
                    for area in (0, 1, 3):
                        if not native(0x08179D3C, area):
                            continue
                        # Use Bulbasaur as an out-of-pool sentinel. The map's own pool must supply the roll.
                        values = Counter(native(0x08179A78, 1, area) for _ in range(48))
                        for n in values:
                            assert 1 <= n <= 493 and native(0x08179688, n), (mid, n, area)
                            assert native(0x081755C4, group, num, n), (mid, n, area)
                            if area:
                                assert native(0x081799F4, n)
                        samples[str(area)] = dict(sorted(values.items()))
                print(hex(mid), hex(owner), list(result["fases"][0]), flush=True)
        finally:
            c.stop()
    return log


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("lib", type=Path)
    arg.add_argument("ed", choices=["Normal", "Hard"])
    arg.add_argument("out", type=Path)
    profile = arg.add_mutually_exclusive_group()
    profile.add_argument("--lua", type=Path)
    profile.add_argument(
        "--costa", action="store_true", help="Pallet, Rota 115 e Water Path após o #248"
    )
    a = arg.parse_args()
    rom, seed = game(a.ed)
    dest = a.out / a.ed
    if a.lua:
        rom = a.lua / rom.name
        dest = dest / "proposta"
    dest.mkdir(exist_ok=True, parents=True)
    result = lookup(bridge(a.lib), rom, seed, bool(a.lua), a.costa)
    (dest / "fases.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
