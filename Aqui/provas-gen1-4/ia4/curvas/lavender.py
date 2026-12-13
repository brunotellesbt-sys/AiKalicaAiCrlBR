"""Check the separate #224 beach against the nine fixes without shipping it."""

import argparse
import ctypes
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PILOT = HERE.parent / "lavender/transferencia"
sys.path[:0] = [str(PILOT), str(ROOT / "mods/hoenn/gen1-4-curvas-praia")]
from curvas import EDITIONS, digest, install, transform
from ensaio import BEACH, LUA, attach, fixture, fixture_chart, inspect, panorama, play


def test_coast(source, ed):
    coast = fixture(source, beach=BEACH)
    with ZipFile(LUA / "provas.zip") as archive:
        chart = fixture_chart(coast, archive, ed)
    return attach(coast), chart


def check(ed, parent, core, tmp):
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    before = (parent / name).read_bytes()
    after = (ROOT / "roms" / name).read_bytes()
    assert install(before, ed) == after
    first, chart = test_coast(before, ed)
    last, new_chart = test_coast(after, ed)
    assert chart == new_chart and transform(first) == last
    save = (
        ROOT
        / "Aqui/provas-ia2-gen1-4/24-insignias"
        / (ed.lower() + "-24-insignias.sav")
    )
    rom = tmp / "piloto.gba"
    # Render both in the same time-of-day palette. The archived #224 PNG
    # uses daylight, while the cart also renders a night palette.
    rom.write_bytes(first)
    with play(core, rom, save, tmp) as game:
        panorama(game, tmp, full=True, beach=BEACH)
    baseline = tmp / "controle.png"
    (tmp / "mapa.png").rename(baseline)
    rom.write_bytes(last)
    with play(core, rom, save, tmp) as game:
        cameras = inspect(game, last, tmp, beach=BEACH)
    with play(core, rom, save, tmp) as game:
        panorama(game, tmp, full=True, beach=BEACH)
    with Image.open(baseline) as ref, Image.open(tmp / "mapa.png") as new:
        assert ref.size == new.size == (848, 896)
        assert not ImageChops.difference(
            ref.convert("RGB"), new.convert("RGB")
        ).getbbox()
    return {
        "rom_sha256": digest(after),
        "private_sha256": digest(last),
        "reference_sha256": digest(baseline.read_bytes()),
        "cameras": cameras,
    }


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=Path)
    parser.add_argument("bridge", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    core = ctypes.CDLL(str(args.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    report = {}
    for ed in EDITIONS:
        with TemporaryDirectory() as tmp:
            report[ed] = check(ed, args.parent, core, Path(tmp))
            print(ed, "96.6 OK")
    args.report.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
