"""Check the remaining isolated tips. No edits to the maps or the loaded game."""
import argparse
import ctypes
import json
from pathlib import Path
import tempfile

from percorrer import (BUTTONS, CARDINAL, HERE, Run, Source, _neighbor, bind_chart_and_blocks,
                       digest, grid_word, image, prepare, profile, symbols)
from inventario import inspect
from prepare_surf_pilots import LAYER, PILOTS, live_plan


def routes(view):
    plan = live_plan(view)
    pixels = set(map(tuple, plan['route_pixels'])) - set.union(*PILOTS.values())
    for kind, text, _, _, _, _, decision in inspect(view):
        if decision != 'revisar em campo':
            continue
        assert kind == 'ponta'
        x, y = map(int, text.split(','))
        # The only route pixel touching the apparent end must be the way back.
        reverse, = [d for d, (dx, dy) in CARDINAL.items() if (x+dx, y+dy) in pixels]
        dx, dy = CARDINAL[reverse]
        gx, gy = 8*(x+dx)+4, 8*(y+dy)+4
        start, = [(r['name'], gx-ox, gy-oy) for r in plan['chunks'] for ox, oy in [r['origin']]
                  if ox <= gx < ox+r['width'] and oy <= gy < oy+r['height']]
        forward, = [d for d, delta in CARDINAL.items() if delta == (-dx, -dy)]
        yield text, start, forward, reverse


def check(core, folder, view, table, edition, start, forward, reverse, frame):
    seed = folder/'seed.sav'
    seed.write_bytes(prepare(edition, 'surf', *start))
    game = Run(core, folder/'pokeemerald.gba', seed, folder, table['CB2_Overworld'][0] | 1)
    path = [start]
    blocks = {}

    def observe():
        n, x, y = path[-1]
        assert game.location() == divmod(view.identities[n], 256) and game.position() == (x, y)
        assert game.unlocked() and game.var(0x40dc) == 12 and core.read8(table['gPlayerAvatar'][0]) & 8
        assert grid_word(core, x, y) == view.word(n, x, y) and view.water(n, x, y)

    def step(direction):
        dx, dy = CARDINAL[direction]
        q = _neighbor(view, *path[-1], dx, dy)
        assert q and _neighbor(view, *q, -dx, -dy) == path[-1]
        game.walk(direction, 1)
        core.frames(35, 0)
        path.append(q)
        observe()

    def walk(direction, steps):
        for _ in range(steps):
            step(direction)

    try:
        observe()
        walk(forward, 8)
        center = path[-1]
        for direction, (dx, dy) in CARDINAL.items():
            if direction == reverse:
                continue
            opposite, = [d for d, delta in CARDINAL.items() if delta == (-dx, -dy)]
            count = 0
            while count < 4:
                n, x, y = path[-1]
                word = grid_word(core, x+dx, y+dy)
                if word & 0xc00:
                    break
                step(direction)
                count += 1
            assert count in (2, 3) and word in (0x15f9, 0x1643)
            game.press(BUTTONS[direction], 72, 32)
            observe()
            blocks[direction] = dict(at=path[-1], word=word, distance=count)
            if direction == forward:
                image(core).save(frame)
            walk(opposite, count)
            assert path[-1] == center
        walk(reverse, 8)
        assert path[-1] == start
        return dict(seed_sha256=digest(seed), steps=path, center=center, blocked=blocks, frame_sha256=digest(frame))
    finally:
        core.stop()


def run(source, public, library, edition, output):
    output.mkdir(parents=True, exist_ok=True)
    view = Source(source)
    table = symbols(source)
    marker = source/('.journey-'+LAYER)
    core = ctypes.CDLL(str(library.resolve()))
    core.image.restype = ctypes.c_void_p
    with tempfile.TemporaryDirectory() as td:
        folder = Path(td)
        profile(source, public, edition, table, folder)
        report = dict(edition=edition, rom_sha256=digest(folder/'pokeemerald.gba'),
                      elf_sha256=digest(source/'pokeemerald.elf'), marker_sha256=digest(marker), tips={})
        for point, start, forward, reverse in routes(view):
            print(edition, point, start, forward, flush=True)
            report['tips'][point] = check(core, folder, view, table, edition, start, forward, reverse,
                                          output/(point+'.png'))
        maps = {p[0] for row in report['tips'].values() for p in row['steps']}
        report['blocks'] = bind_chart_and_blocks(Source(folder), sorted(maps), view.js(marker.name)['art_sha256'])
        (output/'pontas.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('source', 'public', 'library'):
        parser.add_argument(arg, type=Path)
    parser.add_argument('edition', choices=['Normal', 'Hard'])
    parser.add_argument('output', type=Path)
    run(**vars(parser.parse_args()))
