"""Compare matching campaign rolls, ports, tournament and level boundaries in mGBA."""

import argparse
import ctypes
import gzip
import json
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "torneio"))
from executar import (
    EDITIONS,
    SEED,
    ROOT,
    ENEMY,
    seed_path,
    campaign,
    context,
    seed_trainer,
    generate,
    digest,
    pokemon,
    create,
    cup,
)

MOD = ROOT / "mods/hoenn/gen1-4-golpes-manuais"
sys.path.insert(0, str(MOD))
from montar import install

PORTS = tuple((1300 + i, ("RED", "LEAF", "BRENDAN", "MAY")[i // 4]) for i in range(16))
ROAD = ((2320, "DIANNE"), (3055, "OWEN"), (2536, "LUCAS"))
STEPS = (5, 20, 40, 100)


def sample(svc, idx, name, offset=0):
    # Alternate seed reproduces the level 1 Wailmer in both editions.
    seed_trainer(svc.c, idx + offset + (0xB560 - SEED if idx == 2536 else 0))
    count = generate(svc, idx, name)
    svc.c.write8(0x02036FD5, 1)
    return [pokemon(svc, ENEMY + 100 * i) for i in range(count)]


def limits(svc):
    teams = {}
    for at in range(1, 101):
        context(svc, 0x0028, 0, 1, at)
        teams[at] = [sample(svc, *case) for case in ROAD]
    # The opponent level can differ from the player's by a few levels.
    # Cover each actual level on both sides of Astonish and Water Gun.
    early = []
    for at in range(1, 13):
        context(svc, 0x0028, 0, 1, at)
        for offset in range(1, 9):
            early.append(sample(svc, 2536, "LUCAS", offset)[0])
    ports = {}
    for at in STEPS:
        context(svc, 0x2513, 0, 1, at)
        ports[at] = [sample(svc, *case) for case in PORTS]
    return dict(
        estrada=teams, lucas=early, portos=ports, metapod=[create(svc, 11, l) for l in range(1, 101)]
    )


def main():
    from batalha import Run, FIELD, Services

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("lib", type=Path)
    p.add_argument("ed", choices=EDITIONS)
    p.add_argument("base232", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("suite", choices=["banco", "limites", "pwt"])
    a = p.parse_args()
    ed = a.ed
    seed = seed_path(ed)
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    base = (a.base232 / name).read_bytes()
    actual = install(base, ed)
    a.out.mkdir(exist_ok=True, parents=True)
    c = ctypes.CDLL(str(a.lib.resolve()))
    c.image.restype = ctypes.c_void_p
    log = dict(save=digest(seed.read_bytes()), roms=[digest(base), digest(actual)])
    for version, raw in [("antes", base), ("depois", actual)]:
        with tempfile.TemporaryDirectory() as tmp:
            rom = Path(tmp) / name
            rom.write_bytes(raw)
            run = Run(c, rom, seed, Path(tmp), FIELD)
            try:
                svc = Services(run)
                assert (c.read8(c.read32(0x030052D0) + 30) & 7) == 2
                if a.suite == "banco":
                    result = campaign(svc, raw)
                elif a.suite == "limites":
                    result = limits(svc)
                else:
                    result = cup(svc)
                log[version] = result
                print(ed, a.suite, version, flush=True)
            finally:
                c.stop()
    data = json.dumps(log, separators=(",", ":")).encode()
    (a.out / f"{a.suite}-{ed}.json.gz").write_bytes(gzip.compress(data, mtime=0))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
