"""Replay the eight extra gyms on the post-Birth Island Lavaridge builds."""

import argparse
import ctypes
import hashlib
import json
import sys
import tempfile
from pathlib import Path

from alcance import Cart, probe
from percorrer import GEOMETRY, ROOT, Run, check_gym

sys.path.insert(0, str(ROOT / "Aqui/integracao-ia1-pos-166"))
from campanha_nativa import circuit, win
from campo import field_ready

MANIFEST = json.loads((ROOT / "mods/hoenn/gen1-4-lavaridge/manifest.json").read_text())


def options(*, compare=False):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", choices=MANIFEST)
    parser.add_argument("rom", type=Path)
    parser.add_argument("bridge", type=Path)
    parser.add_argument("output", type=Path)
    if compare:
        parser.add_argument("parent", type=Path)
    args = parser.parse_args()
    data = args.rom.read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST[args.edition]["target"]
    args.output.mkdir(parents=True, exist_ok=True)
    args.save = (
        ROOT
        / "Aqui/provas-ia2-gen1-4/24-insignias"
        / (args.edition.lower() + "-24-insignias.sav")
    )
    core = ctypes.CDLL(str(args.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    return args, core, data


class CircuitRun(Run):
    def warp(self, location, x, y):
        try:
            super().warp(location, x, y)
        except AssertionError:
            assert self.location() == location and self.position() == (x, y), (
                self.location(),
                self.position(),
                location,
                x,
                y,
            )
            assert field_ready(self, dialogue=True)


def unlock(args, core):
    # Earn the rival victories that are missing from the old 24-badge save.
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        run = CircuitRun(core, args.rom.resolve(), args.save, tmp, 0x081A7A31)
        try:
            party = bytes(core.read8(0x020365CC + i) for i in range(600))
            trainers = []
            for i in range(4):
                trainers.append(win(run, i))
                assert circuit(run) == 0x6D40 | ((1 << (i + 1)) - 1)
                print(args.edition, "rival", trainers[-1], flush=True)
            for i, v in enumerate(party):
                core.write8(0x020365CC + i, v)
            save = args.output / "circuito.sav"
            run.save_continue(save)
            assert circuit(run) == 0x6D4F
            return save, trainers
        finally:
            core.stop()


def main():
    args, core, data = options()
    cart = Cart(data)
    save, trainers = unlock(args, core)
    for index, key in enumerate(GEOMETRY):
        result = {
            "edition": args.edition,
            "rom_sha256": MANIFEST[args.edition]["target"],
            "battery": args.save.name,
        }
        for sight in (False, True):
            with tempfile.TemporaryDirectory() as td:
                tmp = Path(td)
                run = Run(core, args.rom.resolve(), save, tmp, 0x081A7A31)
                result["rival_trainers"] = trainers
                try:
                    run.initial_party = bytes(
                        core.read8(0x020365CC + i) for i in range(600)
                    )
                    if sight:
                        result["sight"] = probe(run, cart, index, key)
                    else:
                        result.update(
                            check_gym(run, data, index, key, args.output, tmp)
                        )
                        outside = run.location(), run.position()
                        run.save_continue(tmp / "outside.sav")
                        assert outside == (run.location(), run.position())
                        assert run.flag(0x1040 + index) and run.flag(0x1048 + index)
                        result["reward_after_outside_continue"] = True
                    print(args.edition, key, "sight" if sight else "route", flush=True)
                finally:
                    core.stop()
        (args.output / (key.lower() + ".json")).write_text(
            json.dumps(result, indent=2) + "\n"
        )


if __name__ == "__main__":
    main()
