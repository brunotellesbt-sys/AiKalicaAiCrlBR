"""Open the Slateport door with a real victory and battery reload at every threshold."""
import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from campanha_nativa import CENTER, FIELD, SEEDS, Run, circuit, win

CITY, DOOR, ROOM = (0, 1), (13, 22), (87, 4)


def prepare_badges(run, total):
    # Withhold Slateport's own badge, so a revisit cannot bypass the rival check.
    flags = [base + i for base in (0x1ab0, 0x1040, 0xb5d) for i in range(8)]
    grant = set([f for f in flags if f != 0x1044][:total])
    for flag in flags:
        addr = run.c.read32(0x030052cc) + 0x1e30 + flag // 8
        mask = 1 << (flag % 8)
        run.c.write8(addr, (run.c.read8(addr) & ~mask) | (mask if flag in grant else 0))
    assert sum(run.flag(f) for f in flags) == total and not run.flag(0x1044)


def door(run, allow):
    run.warp(CITY, *DOOR)
    run.press(64, 22, 160)
    observed = run.location()
    assert observed == (ROOM if allow else CITY), (allow, observed, run.position())
    if not allow:
        assert run.position() == DOOR and not run.unlocked()
    run.resume_walk()
    return list(observed)


def test(library, rom):
    core = ctypes.CDLL(str(library.resolve()))
    core.image.restype = ctypes.c_void_p
    rows = []
    with TemporaryDirectory() as directory:
        folder = Path(directory)
        run = Run(core, rom, SEEDS / 'normal-creation-antes-de-arceus.sav', folder, FIELD)
        try:
            run.warp(CENTER, 9, 4)
            run.interact('up', 1)
            for site, count in enumerate((6, 10, 14, 17)):
                prepare_badges(run, count)
                before = door(run, False)
                trainer = win(run, site)
                expected = 0x6d40 | ((1 << (site + 1)) - 1)
                assert circuit(run) == expected and run.var(0x4083) == 1
                run.save_continue(folder / f'vitoria-{site}.sav')
                assert circuit(run) == expected and run.var(0x4083) == 1
                after = door(run, True)
                rows.append(dict(insignias=count, treinador=trainer, mapa_recusa=before,
                                 mapa_apos_continue=after, circuito=circuit(run), porygon=run.var(0x4083)))
        finally:
            core.stop()
    return dict(rom_sha256=sha256(rom.read_bytes()).hexdigest(), casos=rows)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('library', 'rom', 'report'):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    a.report.write_text(json.dumps(test(a.library, a.rom), indent=2) + '\n')
