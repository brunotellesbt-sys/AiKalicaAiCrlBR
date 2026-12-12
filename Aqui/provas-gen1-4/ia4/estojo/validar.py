"""Open the three Trainer Card pages by controller after a cold Continue."""

import argparse
import ctypes
import hashlib
import json
import sys
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "mods/hoenn/porygon-prayer"))
from test_native import Run

ROMS = {
    "Normal": "bb152f6414d0deb4bf235e376fac3f9fc8fb898f62afd7869da724d011fe57da",
    "Hard": "b2b30bdf5003f66ac2a8b6cd7eb5090b600ebbfc6b479fd060c9a96fa54c9be5",
}


def capture(core):
    pixels = ctypes.string_at(core.image(), 240 * 160 * 4)
    return Image.frombytes("RGBA", (240, 160), pixels).convert("RGB")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=ROMS)
    p.add_argument("rom", type=Path)
    p.add_argument("bridge", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument(
        "--lavaridge", action="store_true", help="Require the Lavaridge build"
    )
    args = p.parse_args()
    rom_hash = hashlib.sha256(args.rom.read_bytes()).hexdigest()
    expected = ROMS[args.edition]
    if args.lavaridge:
        manifest = ROOT / "mods/hoenn/gen1-4-lavaridge/manifest.json"
        expected = json.loads(manifest.read_text())[args.edition]["target"]
    assert rom_hash == expected, "Unexpected ROM revision"
    battery = (
        ROOT
        / "Aqui/provas-ia2-gen1-4/24-insignias"
        / (args.edition.lower() + "-24-insignias.sav")
    )
    args.output.mkdir(parents=True, exist_ok=True)
    core = ctypes.CDLL(str(args.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    with tempfile.TemporaryDirectory() as temp:
        run = Run(core, args.rom.resolve(), battery, Path(temp), 0x081A7A31)
        try:
            banks = [
                [core.read16(0x0855F654 + 2 * i) for i in range(8)],
                list(range(0x1AB0, 0x1AB8)),
                list(range(0x1040, 0x1048)),
            ]
            counts = [sum(run.flag(n) for n in bank) for bank in banks]
            assert counts == [8, 8, 8], counts
            location = run.location()
            run.press(8, wait=100)
            actions = [
                core.read8(0x0203AEA0 + i) for i in range(core.read8(0x0203AEAE))
            ]
            player = next(
                i
                for i, a in enumerate(actions)
                if core.read32(0x09091950 + 8 * a + 4) == 0x0821E091
            )
            for _ in range(len(actions)):
                pos = core.read8(0x0203AE9C)
                if pos == player:
                    break
                run.press(128 if pos < player else 64, wait=15)
            assert core.read8(0x0203AE9C) == player
            run.press(1, wait=240)
            assert core.read32(0x030067D8) == 0x0822F4B9
            pages = []
            for i in range(3):
                img = capture(core)
                img.save(args.output / f"pagina-{i + 1}.png")
                pages.append(img.crop((20, 136, 232, 148)).tobytes())
                run.press(256, wait=90)
            assert len(set(pages)) == 3
            assert capture(core).crop((20, 136, 232, 148)).tobytes() == pages[0]
            run.press(512, wait=90)
            assert capture(core).crop((20, 136, 232, 148)).tobytes() == pages[2]
            run.press(2, wait=150)
            assert run.location() == location and run.unlocked()
            result = {
                "edition": args.edition,
                "rom_sha256": rom_hash,
                "battery": battery.name,
                "battery_sha256": hashlib.sha256(battery.read_bytes()).hexdigest(),
                "counts_hoenn_kanto_extra": counts,
                "pages_after_cold_continue": 3,
                "right_wrap": True,
                "left_wrap": True,
                "returned_to_field": True,
            }
            (args.output / "resultado.json").write_text(
                json.dumps(result, indent=2) + "\n"
            )
        finally:
            core.stop()


if __name__ == "__main__":
    main()
