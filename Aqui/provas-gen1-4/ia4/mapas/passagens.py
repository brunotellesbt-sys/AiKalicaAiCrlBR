"""Verify four passages with a specific approach, battery or scripted entrance."""

import argparse
from registro import write_records
import ctypes
import hashlib
from pathlib import Path
import tempfile

from portas import ROMS, ROOT, Run, field_ready, place_outside


def reach(run, destination, button):
    for _ in range(8):
        run.press(button, hold=2 if button == 1 else 12, wait=200)
        if run.location() == destination and field_ready(run):
            return run.position()
    raise AssertionError(("Destination", destination, run.location(), run.position()))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=ROMS)
    p.add_argument("rom", type=Path)
    p.add_argument("bridge", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    sha = hashlib.sha256(a.rom.read_bytes()).hexdigest()
    assert sha == ROMS[a.edition]
    saves = ROOT / "Aqui/provas-ia2-gen1-4"
    campaign = "24-insignias/" + a.edition.lower() + "-24-insignias.sav"
    results = []
    cases = [
        (
            "MAP_RUSTBORO_CITY_GYM",
            "Littleroot-" + a.edition + ".sav",
            (0, 3),
            (27, 20),
            (11, 3),
            (5, 19),
            64,
            128,
        ),
        (
            "MAP_JOURNEYGALACTICHALL",
            "galactic-final/" + a.edition.lower() + "-galactic-concluida.sav",
            (24, 66),
            (37, 4),
            (83, 21),
            (15, 34),
            1,
            128,
        ),
        ("MAP_SCORCHED_SLAB", campaign, (0, 35), (19, 24), (24, 73), (7, 16), 64, 128),
        (
            "MAP_TERRA_CAVE_ENTRANCE",
            campaign,
            (24, 104),
            (14, 2),
            (24, 105),
            (5, 4),
            64,
            128,
        ),
    ]
    c = ctypes.CDLL(str(a.bridge.resolve()))
    for name, battery, origin, point, destination, door, key, back in cases:
        with tempfile.TemporaryDirectory() as td:
            run = Run(c, a.rom.resolve(), saves / battery, Path(td), 0x081A7A31)
            try:
                place_outside(run, origin, *point)
                if key == 1:
                    run.press(64, hold=2, wait=40)
                entered = reach(run, destination, key)
                assert entered == door, (name, entered, door)
                returned = reach(run, origin, back)
                assert abs(point[0] - returned[0]) + abs(point[1] - returned[1]) <= 3, (
                    name,
                    returned,
                )
                results.append(
                    dict(
                        map_id=name,
                        bateria=battery,
                        origem=origin,
                        partida=point,
                        destino=destination,
                        chegada=entered,
                        retorno=returned,
                    )
                )
                print(a.edition, name, entered, returned, flush=True)
            finally:
                c.stop()
    write_records(a.output, a.edition, sha, "results", results)


if __name__ == "__main__":
    main()
