"""Controller proof on the private source build, with batteries from campanha.py."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile

from campanha import MOON, bridge
from percorrer import (BUTTONS, CARDINAL, GRID, Run, Source, bind_chart_and_blocks,
                       capture_atlas, digest, elf_rom_bytes, grid_word, image, profile, symbols)
from gravar import cross_door
from prepare_lunar_beach import LAYER, MOON as ISLAND, SEA as CHANNEL
from retorno import FIXTURE

PATH = [('up', 5), ('right', 8), ('up', 8), ('right', 16), ('up', 19)]
LAP = [('left', 6), ('up', 8), ('right', 1), ('up', 3), ('right', 10),
       ('down', 3), ('right', 1), ('down', 8), ('left', 6)]


def camera(game, table, folder, label):
    """Sample the same world cells and sprite-free strips from either side."""
    core = game.c
    core.frames(210, 0)
    name, shift = (ISLAND, 1) if game.location() == MOON else (CHANNEL, 0)
    layout = core.read32(table['gMapHeader'][0])
    assert layout == table[name + '_Layout'][0]
    assert core.read32(GRID) == (68 if shift else 23)
    x, y = game.position()
    words = [grid_word(core, x + dx, y + dy + shift) for dy in range(-4, 4) for dx in range(-7, 8)]

    def memory(addr, size):
        return bytes(core.read8(addr+i) for i in range(size))

    phases = {}
    for _ in range(64):
        phase = sha256(memory(0x6000000 + 32*0x1C6, 64)).hexdigest()
        if phase not in phases:
            gfx = b''.join(memory(0x6000000 + 32*i, 32)
                           for i in (0x24E, 0x24F, 0x25E, 0x25F, 0x2EC, 0x2ED, 0x2FC, 0x2FD))
            palettes = b''.join(memory(0x5000000 + 32*i, 32) for i in (0, 4, 9))
            frame = image(core)
            top = 8 + 16*shift
            pixels = b''.join(frame.crop((a, top, b, top+128)).tobytes()
                              for a, b in [(0, 80), (144, 240)])
            frame.save(folder/f'{label}-{phase[:8]}.png')
            phases[phase] = [sha256(raw).hexdigest() for raw in (gfx, palettes, pixels)]
        core.frames(2, 0)
    assert len(phases) == 8
    return dict(layout=layout, words=words, phases=phases)


def observe(game, table, view, expected, surf):
    n, x, y = expected
    current = game.location(), game.position(), game.c.read8(table['gPlayerAvatar'][0]) & 31
    assert current == (divmod(view.identities[n], 256), (x, y), 8 if surf else 1), (current, expected)
    assert game.var(0x40dc) == 13 and game.unlocked()
    word = grid_word(game.c, x, y)
    assert word == view.word(*expected) and word >> 10 == (4 if surf else 12), (expected, hex(word))
    return [*expected, word]


def crossing(game, table, out, direction):
    core = game.c
    addr = table['gTotalCameraPixelOffsetY'][0]
    start = game.position()
    initial = core.read16(addr)
    dy = CARDINAL[direction][1]
    for _ in range(40):
        core.frames(1, BUTTONS[direction] if game.position() == start else 0)
        if (initial-core.read16(addr))*dy % 16 == 8:
            image(core).save(out/f'travessia-{direction}.png')
            break
    else:
        raise AssertionError(('Camera did not move', start, direction))
    core.frames(24, 0)
    assert (initial-core.read16(addr))*dy % 65536 == 16


def journey(game, table, view, out):
    core = game.c
    track, charts, saves = [], {}, {}

    def at(label=None):
        x, y = game.position()
        row = observe(game, table, view, (ISLAND, x, y), y >= 23)
        if label:
            core.frames(40, 0)
            image(core).save(out/f'{label}.png')
        return row

    def chart(label, gps):
        def snap(tag):
            pointer = core.read32(table['sJourneyWorldMap'][0])
            state = [core.read8(pointer+i) for i in range(2060, 2065)]
            assert tuple(state[:2]) == gps, (label, state, gps)
            charts[label+'-'+tag] = state
            image(core).save(out/f'{label}-{tag}.png')
        capture_atlas(dict(lib=core, s={k: v[0] for k, v in table.items()}, press=game.press,
                           step=lambda frames: core.frames(frames, 0), picture=snap))
        game.press(2, wait=200)
        game.press(2, wait=90)
        assert game.unlocked()

    def save(label):
        here = at()
        game.save_continue(out/f'{label}.sav')
        assert at(label) == here
        saves[label] = here

    def walk(route, lap=False):
        for direction, count in route:
            for _ in range(count):
                x, y = game.position()
                dx, dy = CARDINAL[direction]
                game.walk(direction, 1)
                core.frames(32, 0)
                assert game.position() == (x+dx, y+dy)
                track.append(at())
                if lap:
                    if game.position() == (29, 11):
                        save('noroeste')
                    if game.position() == (39, 11):
                        save('nordeste')
                        chart('nordeste', (100, 31))
                    if game.position() == (40, 15):
                        chart('leste', (100, 32))
                    if game.position() == (34, 9):
                        at('norte')
                elif len(track) <= 56:
                    if game.position() == (10, 50):
                        at('primeira-curva')
                    if game.position() == (34, 42):
                        save('curva')
                        chart('curva', (99, 35))

    walk(PATH)
    assert game.position() == (34, 23)
    at('chegada')
    walk([('up', 3)])
    save('praia')
    chart('praia', (99, 32))
    walk(LAP, lap=True)
    assert game.position() == (34, 20)
    hall = cross_door(game, 64, (83, 5))
    assert hall == [14, 19]
    image(core).save(out/'vestibulo.png')
    game.walk('left', 1)
    back = cross_door(game, 16, MOON)
    assert back == [34, 20]
    core.frames(90, 0)
    save('saida')
    walk([('down', 2)])
    game.press(128, wait=72)
    for _ in range(12):
        if core.read8(table['gPlayerAvatar'][0]) & 8:
            break
        game.press(1, wait=60)
    core.frames(160, 0)
    assert game.position() == (34, 23), game.position()
    track.append(at('surf'))
    walk([({'up': 'down', 'right': 'left'}[d], n) for d, n in reversed(PATH)])
    assert game.position() == (10, 55)
    return dict(track=track, saves=saves, charts=charts, hall=hall, back=back)


def replay(source, base, library, ed, out):
    proof = json.loads((out/'campanha.json').read_bytes())
    assert proof['edition'] == ed and [r['x'] for r in proof['cases']] == list(range(1, 7))
    core = bridge(library)
    table = symbols(source)
    assert table['gBackupMapLayout'][0] == GRID
    view = Source(source)
    report = dict(edition=ed, parent=proof['rom'], cases=[], bumps=[], cameras={}, markers={})
    for layer in (LAYER, FIXTURE):
        marker = source/('.journey-'+layer)
        meta = json.loads(marker.read_bytes())
        for name, expected in meta['prepared_sha256'].items():
            assert digest(source/name) == expected
        report['markers'][layer] = digest(marker)
        (out.parent/marker.name).write_bytes(marker.read_bytes())
    elf_rom_bytes((source/'pokeemerald.elf').read_bytes(), (source/'pokeemerald.gba').read_bytes())
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        rules = profile(source, base, ed, table, tmp)
        rom = tmp/'pokeemerald.gba'
        art = view.js('.journey-'+LAYER)['art_sha256']
        report.update(rom=digest(rom), elf=digest(source/'pokeemerald.elf'),
                      template=digest(source/'pokeemerald.gba'), rules=rules,
                      blocks=bind_chart_and_blocks(Source(tmp), [CHANNEL, ISLAND], art))
        for x in [3, 1, 2, 4, 5, 6]:
            print(ed, 'coluna', x, flush=True)
            seed = out/f'v12-{x}.sav'
            assert digest(seed) == proof['cases'][x-1]['battery']
            game = Run(core, rom, seed, tmp, table['CB2_Overworld'][0] | 1)
            try:
                point = (CHANNEL, x, 0)
                origin = observe(game, table, view, point, True)
                assert grid_word(core, x, -1) == 0x112b
                game.save_continue(out/f'v13-{x}.sav')
                assert origin == observe(game, table, view, point, True)
                assert grid_word(core, x, -1) == 0x112b
                if x == 3:
                    cameras = report['cameras']
                    cameras['sul'] = camera(game, table, out, 'sul')
                    crossing(game, table, out, 'up')
                else:
                    game.walk('up', 1)
                landing = (ISLAND, x+7, 55)
                north = observe(game, table, view, landing, True)
                if x in (1, 6):
                    direction = 'left' if x == 1 else 'right'
                    word = grid_word(core, x+7+CARDINAL[direction][0], 55)
                    assert word == 0x1643, hex(word)
                    game.press(BUTTONS[direction], 26, 36)
                    assert north == observe(game, table, view, landing, True)
                    image(core).save(out/f'recife-{direction}.png')
                    report['bumps'].append([*north, direction, word])
                if x == 3:
                    cameras['norte'] = camera(game, table, out, 'norte')
                    report['journey'] = journey(game, table, view, out)
                    crossing(game, table, out, 'down')
                else:
                    game.walk('down', 1)
                assert origin == observe(game, table, view, point, True)
                if x == 3:
                    cameras['retorno'] = camera(game, table, out, 'retorno')
                    for key in ('words', 'phases'):
                        assert cameras['sul'][key] == cameras['norte'][key] == cameras['retorno'][key]
                    game.walk('down', 15)
                    core.frames(45, 0)
                    report['port'] = observe(game, table, view, ('JourneyRoute12Shipyard', 1, 1), True)
                    image(core).save(out/'volta.png')
                report['cases'].append([origin, north, origin])
            finally:
                core.stop()
    report['files'] = {p.name: digest(p) for p in sorted(out.iterdir()) if p.is_file() and p.name != 'percurso.json'}
    (out/'percurso.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    source, base, library, ed, out = sys.argv[1:]
    replay(Path(source), Path(base), Path(library), ed, Path(out))
