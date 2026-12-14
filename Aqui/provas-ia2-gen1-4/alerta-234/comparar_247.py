"""Confere em pasta temporária a convivência dos dois PRs sobre o #245."""

from hashlib import sha256
from pathlib import Path
import argparse
import json
import runpy

ROOT = Path(__file__).resolve().parents[3]
COAST = runpy.run_path(str(ROOT / "mods/hoenn/gen1-4-pallet-rota115/montar.py"))


def diff(a, b):
    assert len(a) == len(b)
    for start in range(0, len(a), 4096):
        end = start + 4096
        if a[start:end] != b[start:end]:
            for i in range(start, end):
                if a[i] != b[i]:
                    yield i


def compare(base, pack, output):
    if not __debug__:
        raise ValueError("Execute sem -O.")
    gym = runpy.run_path(str(pack / "montar_plantas.py"))
    meta = json.loads((pack / "manifest.json").read_bytes())
    output.mkdir(parents=True, exist_ok=False)
    code = COAST["compile_code"]()
    report = {}
    for ed in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        old = (base / name).read_bytes()
        coast = COAST["transform"](old, code)
        gyms = gym["transform"](old)
        assert sha256(gyms).hexdigest() == meta[ed]["rom_sha256"]
        a, b = set(diff(old, coast)), set(diff(old, gyms))
        assert a.isdisjoint(b)
        both = COAST["install"](gyms, ed)
        assert both == COAST["transform"](gyms, code)
        assert both == gym["transform"](coast)
        assert set(diff(gyms, both)) == a
        assert set(diff(coast, both)) == b
        (output / name).write_bytes(both)
        report[ed] = {
            "base": sha256(old).hexdigest(),
            "ginasios": sha256(gyms).hexdigest(),
            "exteriores": sha256(coast).hexdigest(),
            "bytes_ginasios": len(b),
            "bytes_exteriores": len(a),
            "sobreposicao": len(a & b),
            "duas_ordens": sha256(both).hexdigest(),
        }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("base", "pack", "output"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    compare(args.base, args.pack, args.output)
