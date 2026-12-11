"""Play the closed branches, the two harbor exits and the southern passage in mGBA."""
import argparse
import ctypes
import struct
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from lavender_campanha import BACKGROUND, Fields, GEOMETRY, HERE, ROOT, REEF, WATER, TRAINERS, _neighbor
sys.path[:0] = [str(HERE.parent / 'provas-gen1-4/ia3/fechamento'), str(ROOT / 'mods/hoenn/porygon-prayer')]
from preparar_save import prepare
from test_native import Run, OBJECTS
from validate_lavender_coast_cut import BARRIERS, ENTRANCES

KEY = {(1, 0): 16, (-1, 0): 32, (0, -1): 64, (0, 1): 128}
GRID = 0x03002610


def check(library, rom, edition):
    raw = rom.read_bytes()
    view = Fields(raw)
    core = ctypes.CDLL(str(library.resolve()))
    core.image.restype = ctypes.c_void_p
    result = dict(rom_sha256=sha256(raw).hexdigest(), barreiras={}, porto={})
    chunks = json.loads(gzip.decompress(GEOMETRY.read_bytes()))['chunks']

    def point_at(x, y):
        match, = [(r['name'], x - r['origin'][0], y - r['origin'][1]) for r in chunks
                  if r['origin'][0] <= x < r['origin'][0] + r['width']
                  and r['origin'][1] <= y < r['origin'][1] + r['height']]
        return match

    with TemporaryDirectory() as directory:
        work = Path(directory)

        def state(run):
            return view.names[run.location()], *run.position()

        def start(point):
            save = work / 'surf.sav'
            save.write_bytes(prepare(edition, 'surf', *point))
            run = Run(core, rom, save, work, field_callback=0x081a7a31)
            assert state(run) == point and core.read8(0x02001560) & 8
            core.write8(0x0203bd5c, 1)  # Isolate the navigation from random battles.
            return run

        def walk(run, target, direction):
            if not run.unlocked():
                run.resume_walk()  # A Match Call can interrupt the return trip.
            for _ in range(100):
                if state(run) == target:
                    break
                core.frames(1, KEY[direction])
            else:
                raise ValueError(f'Passagem interrompida em {state(run)}, destino {target}, callback={core.read32(0x030067d8):#x}, livre={run.unlocked()}, atores={run.visible()}')
            core.frames(24, 0)
            assert state(run) == target and core.read8(0x02001560) & 8

        for label, (point, direction) in BARRIERS.items():
            run = start(point)
            try:
                name, x, y = point
                dx, dy = direction
                gx, gy = x + dx, y + dy
                assert view.word(name, gx, gy) == REEF
                cell = core.read32(GRID + 8) + 2 * ((gy + 7) * core.read32(GRID) + gx + 7)
                assert core.read16(cell) == REEF
                core.frames(90, KEY[direction])
                core.frames(30, 0)
                assert state(run) == point and core.read8(0x02001560) & 8
                result['barreiras'][label] = list(point)
            finally:
                core.stop()
        for label, (point, direction) in ENTRANCES.items():
            run = start(point)
            try:
                target = _neighbor(view, *point, *direction)
                assert target and target[0] in ('JourneyAtlasCoast07', 'JourneyAtlasCoast08')
                walk(run, target, direction)
                walk(run, point, tuple(-v for v in direction))
                result['porto'][label] = [point, target, state(run)]
            finally:
                core.stop()

        result['nadadores'] = {}
        for script, destination, x, y in TRAINERS.values():
            starts = [(destination, x + dx, y + dy) for dx, dy in KEY
                      if 0 <= x + dx < view.layout(destination)['width']
                      and 0 <= y + dy < view.layout(destination)['height']
                      and view.word(destination, x + dx, y + dy) == WATER]
            run = start(starts[0])
            try:
                active = [OBJECTS + 36 * i for i in range(16) if core.read8(OBJECTS + 36 * i) & 1]
                swimmer, = [obj for obj in active if core.read8(obj + 8) == 1 and
                            (core.read16(obj + 16) - 7, core.read16(obj + 18) - 7) == (x, y)]
                result['nadadores'][script] = [destination, x, y, core.read16(swimmer + 4)]
            finally:
                core.stop()

        # The main lane runs east–west on Atlas row 60, just south of the cut.
        # Map pixels 74–95 on row 60 join the foot of the western cut to the
        # Lavender lane. Compare each seam to the physical map connection.
        lane = [point_at(x, 484) for x in range(596, 765)]
        scenery = set()
        runs = struct.unpack_from('<I', raw, 0x1a471c + 188)[0]
        for ident, y, left, right in struct.iter_unpack('<HBBB', raw[BACKGROUND:BACKGROUND + 5 * runs]):
            name = view.names[divmod(ident, 256)]
            scenery.update((name, x, y) for x in range(left, right))
        assert all(p not in scenery and view.word(*p) == WATER for p in lane)
        run = start(lane[0])
        try:
            for route, direction in ((lane, (1, 0)), (lane[::-1], (-1, 0))):
                for point, target in zip(route, route[1:]):
                    assert _neighbor(view, *point, *direction) == target
                    walk(run, target, direction)
            result['corredor_sul'] = dict(extremos=[lane[0], lane[-1]], passos=2 * (len(lane) - 1),
                                          mapas=list(dict.fromkeys(name for name, _, _ in lane)))
        finally:
            core.stop()
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('edition', choices=['Normal', 'Hard'])
    for name in ('library', 'rom', 'report'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    args.report.write_text(json.dumps(check(args.library, args.rom, args.edition), indent=2) + '\n')
