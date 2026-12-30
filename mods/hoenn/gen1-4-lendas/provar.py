"""mGBA. Bateria de campanha e posições preparadas, diálogos pelo direcional e botões."""

import ctypes
from hashlib import sha256
import json
import os
from pathlib import Path
from runpy import run_path
import sys
from zipfile import ZipFile

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sea = run_path(str(HERE.parent / "gen1-4-ever-grande/provar.py"))
build = run_path(str(HERE / "montar.py"))


def run(lib, base, current, out, ed):
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder = out / ed
    folder.mkdir(exist_ok=True, parents=True)
    seed = folder / "inicio.sav"
    with ZipFile(ROOT / f"Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{ed}.zip") as z:
        seed.write_bytes(z.read("A/lilycove.sav"))
    file = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    rom = current / file
    log = {
        "edicao": ed,
        "antes": sha256((base / file).read_bytes()).hexdigest(),
        "depois": sha256(rom.read_bytes()).hexdigest(),
    }

    def boot(path, battery):
        g = sea["SeaRun"](c, path.resolve(), battery.resolve(), folder, sea["field"]["FIELD"])
        g.output, g.inputs, g.steps, g.meta = folder, [], [], {}
        g.fast_text()
        c.frames(80, 0)
        return g

    def save(tag):
        sym = sea["SYM"]
        g.press(8, 2, 110)
        count = c.read8(sym["sNumStartMenuActions"])
        actions = [c.read8(sym["sCurrentStartMenuActions"] + i) for i in range(count)]
        (index,) = [
            i
            for i, action in enumerate(actions)
            if c.read32(sym["sStartMenuItems"] + action * 8 + 4) & ~1 == 0x0821DF28
        ]
        for _ in range(count):
            if c.read8(sym["sStartMenuCursorPos"]) == index:
                break
            g.press(128, 2, 20)
        g.press(1, 2, 120)
        g.press(1, 2, 150)
        g.press(1, 2, 700)
        battery = folder / f"{tag}.sav"
        assert c.export_save(os.fsencode(battery))
        c.stop()
        return boot(rom, battery)

    def var(n, value):
        c.write16(c.read32(0x030052CC) + 0x2198 + 2 * (n - 0x4000), value)

    def states():
        return [g.var(i) for i in range(0x4076, 0x407B)]

    def snap(tag):
        raw = ctypes.string_at(c.image(), 240 * 160 * 4)
        Image.frombytes('RGBA', (240, 160), raw).convert('RGB').save(folder / (tag + '.png'))

    def positions():
        return {
            c.read8(a + 8): c.read16(a + 4)
            for a in range(0x2001590, 0x2001590 + 16 * 36, 36)
            if c.read8(a) & 1 and 225 <= c.read8(a + 8) <= 229
        }

    def talk(tag, old=False, decline=False, record=True):
        name = tag.split('_')[0]
        if name == 'signal':
            k, x, y = (14, 9), 2, 2
        else:
            _, k, x, y, *_ = next(row for row in build['ACTORS'] if row[0] == name)
        dx, dy, btn = {
            'keeper': (-1, 0, 16),
            'lookout': (-1, 0, 16),
            'race': (1, 0, 32),
            'prints': (1, 0, 32),
        }.get(name, (0, 1, 64))
        g.warp(k, x + dx, y + dy)
        c.frames(90, 0)
        g.press(btn, 1, 20)
        assert g.position() == (x + dx, y + dy)
        if old and name != 'signal':
            snap(tag + '-antes')
            return
        g.press(1, 2, 105)
        assert not g.unlocked(), tag
        seen = set()
        for i in range(50):
            if g.unlocked():
                break
            seen.update(positions().values())
            if record:
                snap(tag + ('-base-' if old else '-') + str(i))
            g.press(2 if decline else 1, 2, 64)
        assert g.unlocked() and not positions(), (tag, positions())
        # No summoned Pokémon in either harbor, including on repeat visits.
        if k in ((13, 10), (76, 50)):
            assert not seen, (tag, seen)
        scenes = {'amalia': (243,), 'keeper': (244,), 'amalia_2': (245, 250), 'sketch': (380, 381)}
        if not old and tag in scenes:
            assert {0x4000 + n for n in scenes[tag]} <= seen, (tag, seen)
            log.setdefault('aparições', {})[tag] = [list(k), sorted(seen)]
        print(ed, tag, i, states(), flush=True)
        if record and not old:
            log.setdefault('cenas', {})[tag] = states()

    def key_items():
        p = 0x02006B74 + 4 * 8
        start = c.read32(p)
        return range(start, start + 4 * (c.read16(p + 4) & 1023), 4)

    def count(item):
        key = c.read16(c.read32(0x030052D0) + 0xB4)
        return sum(c.read16(q + 2) ^ key for q in key_items() if c.read16(q) == item)

    def ticket(tag, item, permit):
        assert not g.flag(permit) and count(item) == 0
        free = [(q, c.read32(q)) for q in key_items() if not c.read16(q)]
        assert free
        for q, _ in free:
            c.write16(q, 727)
            c.write16(q + 2, c.read16(c.read32(0x030052D0) + 0xB4) ^ 1)
        talk(tag + '_full')
        assert not g.flag(permit) and count(item) == 0
        for q, word in free:
            c.write32(q, word)
        talk(tag + '_retry')
        assert g.flag(permit) and count(item) == 1
        talk(tag + '_again', record=False)
        assert g.flag(permit) and count(item) == 1
        log.setdefault('itens', {})[item] = count(item)

    def prepare():
        # Skip unrelated calls from the fixture, set its Galactic milestone.
        var(0x405A, 7)
        var(0x40D2, 2)
        assert g.var(0x40FE) == 7

    def cave():
        talk('lookout')
        assert g.var(0x407A) == 0x3502
        try:
            g.warp((35, 72), 33, 18)
        except AssertionError:
            # The cave transition can outlast warp's standard 210 frames.
            c.frames(200, 0)
        assert g.unlocked() and g.location() == (35, 72) and g.position() == (33, 18)
        assert g.var(0x407A) == 0x3503
        talk('lookout_2')
        assert g.var(0x407A) == 0x3504

    def boat():
        # Presenting all three together sends the player to Faraway first.
        # Use the same starting point for the other two trips.
        log['viagens'] = []
        for n, dest in enumerate((5, 2, 4)):
            g.warp((13, 10), 8, 11)
            c.frames(90, 0)
            g.press(64, 2, 22)
            g.press(1, 2, 160)
            for _ in range(40):
                if g.unlocked():
                    break
                if any(
                    c.read8(a + 4) and c.read32(a) == 0x0820CBA1
                    for a in range(0x03006D3C, 0x03006D3C + 640, 40)
                ):
                    c.frames(50, 0)
                    data = [c.read8(0x030018B8 + i) for i in range(7)]
                    menu = data[: data.index(255)]
                    snap('destinos' + str(n))
                    if n == 2:
                        log['destinos'] = menu
                        assert set(menu) >= {2, 4, 5}
                    # The default is EXIT.
                    for _ in range(len(menu) - 1 - menu.index(dest)):
                        g.press(64, 2, 25)
                g.press(1, 2, 90)
            c.frames(210, 0)
            print(ed, dest, g.location(), g.position(), g.unlocked(), flush=True)
            assert g.unlocked() and g.location() == {5: (26, 56), 2: (26, 9), 4: (26, 59)}[dest]
            log['viagens'].append(g.location())
            snap('ilha' + str(dest))
        assert all(g.flag(flag) for flag in (0x1AE, 0x1AF, 0x1B0))
        talk('sailor_return', record=False)
        talk('artist_return', record=False)
        assert all(count(item) == 1 for item in (728, 730, 731))

    def cast():
        # Change only the test copy after the last battery. Enter the three
        # scenes which place the partner before their first line.
        log['elenco'] = {}
        for hero, partners in enumerate(((2, 3, 4), (1, 4, 3), (4, 1, 2), (3, 2, 1)), 1):
            save2 = c.read32(0x030052D0)
            c.write8(save2 + 0x98, hero)
            c.write8(save2 + 0x99, hero ^ 0xA5)
            c.write8(save2 + 16, (hero - 1) % 2)
            var(0x405F, hero)
            var(0x4076, 0x3103)
            var(0x4077, 0x3203)
            var(0x4078, 0x3307)
            for tag, partner in zip(('amalia', 'race', 'lia'), partners):
                _, k, x, y, *_ = next(row for row in build['ACTORS'] if row[0] == tag)
                dx, dy, btn = (1, 0, 32) if tag == 'race' else (0, 1, 64)
                g.warp(k, x + dx, y + dy)
                c.frames(75, 0)
                g.press(btn, 1, 20)
                g.press(1, 2, 95)
                name = bytes(c.read8(0x0203B4A8 + i) for i in range(8)).split(b'\xff')[0]
                expected = ('RED', 'LEAF', 'BRENDAN', 'MAY')[partner - 1]
                assert name == build['encode'](expected), (hero, tag, name, expected)
                assert positions()[225] == (243, 251, 0, 89)[partner - 1]
                snap(f'hero{hero}-{tag}')
                for _ in range(30):
                    if g.unlocked():
                        break
                    g.press(2, 2, 60)
                assert g.unlocked() and not positions()
            log['elenco'][hero] = partners

    g = boot(base / file, seed)
    prepare()
    for name, *_ in build['ACTORS']:
        talk(name, old=True)
    talk('signal', old=True)
    c.stop()

    g = boot(rom, seed)
    prepare()
    color = g.var(0x40D5)
    talk('pier')
    talk('amalia_no', decline=True, record=False)
    assert states() == [0] * 5
    talk('amalia')
    assert states()[0] == 0x3101
    talk('keeper')
    assert states()[0] == 0x3102
    g = save('corda')
    assert states()[0] == 0x3102
    log['continue_corda'] = states()
    talk('amalia_2')
    talk('amalia_3')
    assert states()[0] == 0x3103
    for n, tag in enumerate(('race', 'prints', 'plate'), 1):
        talk(tag)
        assert states()[1] == 0x3200 + n
    talk('race_2')
    talk('lia')
    assert states()[2] == 0x3300
    from itertools import permutations

    log['ordens'] = []
    for order in list(permutations(range(3)))[0 if ed == 'Normal' else 1 :: 2]:
        var(0x4078, 0x3300)
        mask = 0
        for bit in order:
            name = ('uxie', 'mesprit', 'azelf')[bit]
            talk(name, record=not log['ordens'])
            mask |= 1 << bit
            assert states()[2] == 0x3300 + mask
            if not log['ordens'] and mask == 1 << bit:
                talk(name, record=False)
                assert states()[2] == 0x3300 + mask
        talk('lia_2', record=not log['ordens'])
        assert states()[2] == 0x3308
        log['ordens'].append(order)
    talk('lia_3')
    talk('artist')
    assert not g.flag(0xBA9) and count(728) == 0
    talk('sketch_no', decline=True, record=False)
    assert states()[3] == 0
    talk('sketch')
    assert states()[3] == 0x3401 and count(728) == 0
    ticket('artist', 728, 0xBA9)
    assert g.var(0x403F) == 0 and g.var(0x40D5) == color and states()[3] == 0x3401
    talk('archive')
    assert states()[4] == 0x3501
    talk('trap')
    assert states()[4] == 0x3502
    if ed == 'Normal':
        cave()
    ticket('sailor', 731, 0xBCC)
    if ed == 'Hard':
        cave()
    talk('signal')
    assert g.flag(0xBCB) and count(730) == 1
    log['itens'][730] = count(730)
    log['final'] = states()
    g = save('desfechos')
    assert states() == log['final'] and all(count(item) == 1 for item in (728, 730, 731))
    talk('artist_back', record=False)
    talk('sailor_back', record=False)
    assert all(count(item) == 1 for item in (728, 730, 731))
    boat()
    cast()
    c.stop()
    (folder / 'teste.json').write_text(json.dumps(log, indent=2) + '\n')


if __name__ == '__main__':
    run(*map(Path, sys.argv[1:5]), sys.argv[5])
