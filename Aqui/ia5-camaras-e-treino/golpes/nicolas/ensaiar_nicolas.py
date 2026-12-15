"""Generate trainer parties with the actual campaign code in unthrottled mGBA."""

import argparse
import ctypes
import gzip
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "manuais"))
from ensaiar import EDITIONS, ROOT, campaign, context, cup, digest, limits, sample, seed_path
from batalha import FIELD, Run, Services

PACK = ROOT / "mods/hoenn/gen1-4-nicolas"
SEEDS = 9


def sweep(svc):
    rows = []
    for at in range(1, 101):
        context(svc, 0x2513, 0, 1, at)
        rows.append(
            {
                "3358": [sample(svc, 3358, "NICOLAS", shift) for shift in range(SEEDS)],
                "3160": sample(svc, 3160, "NICOLAS"),
            }
        )
    return rows


def resume(svc, path):
    g = svc.run

    def state():
        return [*g.location(), *g.position(), g.var(0x40DC), g.var(0x405F)]

    before = state()
    # All generated contexts are temporary. Save the untouched party first.
    saved = svc.save_and_continue(path)
    assert before == state() and g.unlocked()
    rows = []
    for level in (40, 49, 50, 57, 100):
        context(svc, 0x2513, 0, 1, level)
        rows.append(sample(svc, 3358, "NICOLAS"))
    return dict(origem=before, save=saved, equipes=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lib", type=Path)
    parser.add_argument("edition", choices=EDITIONS)
    parser.add_argument("base", type=Path)
    parser.add_argument("target", type=Path)
    parser.add_argument("out", type=Path)
    a = parser.parse_args()
    ed = a.edition
    folder = a.out / ed
    folder.mkdir(exist_ok=True, parents=True)
    core = ctypes.CDLL(str(a.lib.resolve()))
    core.image.restype = ctypes.c_void_p
    manifest = json.loads((PACK / "manifest.json").read_bytes())[ed]
    seed = seed_path(ed)
    result = {"bateria": digest(seed.read_bytes())}
    for version, base, key in (("antes", a.base, "parent_sha256"), ("depois", a.target, "rom_sha256")):
        rom = base / f"Pokemon-Journey-Gen1-4-{ed}.gba"
        raw = rom.read_bytes()
        assert digest(raw) == manifest[key]
        result[version] = dict(rom=digest(raw))
        save = folder / ("controle.sav" if version == "antes" else "retomada.sav")
        suites = dict(
            niveis=sweep, continue_save=lambda s: resume(s, save), banco=lambda s: campaign(s, raw)
        )
        if version == "depois":
            suites.update(limites=limits, pwt=cup)
        for name, action in suites.items():
            with TemporaryDirectory() as tmp:
                run = Run(core, rom, seed, Path(tmp), FIELD)
                try:
                    assert core.read8(core.read32(0x030052D0) + 30) & 7 == 2
                    result[version][name] = action(Services(run))
                finally:
                    core.stop()
            print(ed, version, name, flush=True)
    data = json.dumps(result, separators=(",", ":")).encode()
    (folder / "ensaio.json.gz").write_bytes(gzip.compress(data, mtime=0))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Não use -O")
    main()
