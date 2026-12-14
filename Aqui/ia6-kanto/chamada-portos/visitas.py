"""Play the #237 inputs, decline twice, call the guest, leave and return on mGBA."""
import argparse
import ctypes
import hashlib
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from PIL import Image

HERE = Path(__file__).resolve().parent
AQUI = HERE.parents[1]
sys.path.insert(0, str(AQUI / 'alerta-visual-234'))
from capturar import PORTS, Regional, FIELD, LEFT, RIGHT, UP, digest

HEROES = ('RED', 'LEAF', 'BRENDAN', 'MAY')
OFFSETS = {LEFT: (-16, 0), RIGHT: (16, 0), UP: (0, -16)}
A, B = 1, 2


def guest(game):
    buf = bytes(game.c.read8(0x0203b4a8 + i) for i in range(8))
    return ''.join(chr(c - 0xbb + 65) for c in buf.split(b'\xff')[0])


def actor(game, key):
    # Pixel comparison only. The complete screen is kept for visual inspection.
    dx, dy = OFFSETS[key]
    data = ctypes.string_at(game.c.image(), 240*160*4)
    area = Image.frombytes('RGBA', (240, 160), data).convert('RGB')
    tile = area.crop((112+dx, 65+dy, 128+dx, 82+dy))
    return tile.tobytes()


def difference(left, right):
    # Ignore slight palette fluctuations from the in-game clock.
    return sum(abs(a-b) for a, b in zip(left, right)) / len(left)


def visit(game, port, expected, state, reload, collect):
    label, loc, xy, key = port
    game.warp(loc, *xy)
    game.c.frames(140, 0)
    pics = {}

    def shot(step, free, name=''):
        if (game.location() != loc or game.position() != xy or game.unlocked() != free
                or game.progress() != state or game.var(0x4083)
                or game.c.read16(game.c.read32(0x030052d0) + 0x9a)):
            raise ValueError((label, step, game.progress(), game.actors(), game.unlocked()))
        slots = [j for j in range(0x02001590, 0x02001590 + 16*36, 36)
                 if game.c.read8(j) & 1 and game.c.read16(j+4) == 0x3efd]
        dx, dy = OFFSETS[key]
        if len(slots) != 1 or game.actors()[str(game.c.read8(slots[0]+8))] != [xy[0]+dx//16, xy[1]+dy//16]:
            raise ValueError((step, 'invalid port object', game.actors()))
        if collect:
            row = game.photo(label + '-' + step)
            pics[step] = dict(row, sha256=digest(game.output / row['arquivo']))
        if name is not None and guest(game) != name:
            raise ValueError((label, step, 'expected', name, 'got', guest(game)))
        return actor(game, key)

    game.press(key, 1, 42)
    shot('chegada', True, None)
    game.press(A, 2, 90)
    desk = shot('balcao', False)
    game.press(A, 2, 100)
    call = shot('chamada', False)
    if difference(call, desk) > 4:
        raise ValueError('Uninvited rival')
    game.press(B, 2, 100)
    shot('sem-chamar', True)
    game.press(A, 2, 90)
    game.press(A, 2, 100)
    game.press(A, 2, 100)
    rival = shot('visita', False, expected)
    game.press(B, 2, 100)
    shot('partida', False, expected)
    game.press(A, 2, 100)
    back = shot('retorno', True)
    delta = [round(difference(desk, view), 2) for view in (call, rival, back)]
    if delta[0] > 4 or delta[1] < 9 or delta[2] > 4:
        raise ValueError((label, 'sprite', delta))
    result = dict(site=label, delta=delta, images=pics)
    if reload:
        result['save'] = game.save_continue(game.output / (label + '.sav'))
        shot('continue', True, None)
        game.press(key, 1, 42)
        game.press(A, 2, 100)
        shot('reaberto', False)
        game.press(A, 2, 100)
        game.press(B, 2, 100)
        shot('livre', True)
    return result


def run(core, edition, rom, out, home, hero):
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as temp:
        save = Path(temp) / 'base.sav'
        with ZipFile(AQUI / f'integracao-ia1-pos-210/provas/aberturas-{edition}.zip') as z:
            save.write_bytes(z.read(f'{home}/{hero}.sav'))
        g = Regional(core, rom, save, save.parent, FIELD)
        g.output = out
        g.inputs, g.steps, g.meta = [], [], {}
        try:
            g.fast_text()
            start = g.progress()
            kanto = home == '02'
            expected = HEROES[2*int(kanto) + hero%2]
            if (start['insignias'] != [0,0,0] or start['protagonista'] != hero
                    or g.var(0x40fd) != int(kanto) or start['texto'] != 2):
                raise ValueError((start, home, hero, g.var(0x40fd)))
            cases = []
            for i, port in enumerate((*PORTS, PORTS[0])):
                cases.append(visit(g, port, expected, start, i == (hero-2)%4, i < 4))
            record = dict(edition=edition, rom=digest(rom), seed=digest(save), home=home,
                          hero=hero, rival=expected, state=start, visits=cases, inputs=g.inputs)
            (out / 'record.json').write_text(json.dumps(record, separators=(',', ':')))
            print(edition, home, hero, expected, 'OK', flush=True)
        finally:
            core.stop()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bridge')
    parser.add_argument('roms', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--edition', choices=['Normal', 'Hard'])
    parser.add_argument('--leaf', action='store_true')
    args = parser.parse_args()
    core = ctypes.CDLL(args.bridge)
    core.read32.restype = ctypes.c_uint32
    core.image.restype = ctypes.c_void_p
    for ed in ([args.edition] if args.edition else ['Normal', 'Hard']):
        rom = args.roms / f'Pokemon-Journey-Gen1-4-{ed}.gba'
        for home, hero in [('02', 2)] if args.leaf else [(h, i) for h in ('02','18') for i in (2,1,3,4)]:
            run(core, ed, rom.resolve(), args.out / ed / f'{home}-{hero}', home, hero)
