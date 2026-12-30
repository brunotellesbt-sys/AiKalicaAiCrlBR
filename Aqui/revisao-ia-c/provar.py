"""Regressão dirigida da frente C. Só altera cópias locais em uma pasta de teste."""
import argparse
import ctypes
import json
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[2]
base = run_path(str(ROOT / 'mods/hoenn/gen1-4-eventos-obrigatorios/provar.py'))
sea, build = base['sea'], base['build']
from continuidade import special, PARTY
from PIL import Image

STOPS = build['STOPS']
MARKS = (6, 10, 14, 17)
GYMS = build['GYMS']
SILPH = 0x181B
CIRCUIT = 0x3EFD
GUIDE = 0x104


class Trial(sea['SeaRun']):
    def __init__(self, lib, ed, folder, opening=None, roms=ROOT/'roms'):
        folder.mkdir(parents=True, exist_ok=True)
        self.output, self.steps, self.inputs, self.meta = folder, [], [], {}
        rom = roms / f'Pokemon-Journey-Gen1-4-{ed}.gba'
        seed = folder / 'inicio.sav'
        if opening and opening.startswith("A/"):
            archive = f"Aqui/provas-ia2-gen1-4/campanha-v11/{ed}.zip"
        elif opening:
            archive = f'Aqui/integracao-ia1-pos-210/provas/aberturas-{ed}.zip'
        else:
            archive = f'Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{ed}.zip'
        with ZipFile(ROOT / archive) as z:
            seed.write_bytes(z.read(opening or 'A/lilycove.sav'))
        super().__init__(lib, rom, seed, folder, sea['field']['FIELD'])
        self.fast_text()
        lib.frames(80, 0)
        self.log = dict(edicao=ed, rom=sha256(rom.read_bytes()).hexdigest(),
                        base=opening or 'A/lilycove.sav', seed=sha256(seed.read_bytes()).hexdigest(),
                        etapas=[])

    def set_flag(self, n, value):
        p = self.c.read32(0x030052CC) + 0x1E30 + n // 8
        bit = 1 << (n % 8)
        self.c.write8(p, (self.c.read8(p) & ~bit) | (bit if value else 0))

    def set_var(self, n, value):
        self.c.write16(self.c.read32(0x030052CC) + 0x2198 + 2 * (n - 0x4000), value)

    def badges_at(self, h, k, extra):
        for start, count in zip((0xB5D, 0x1AB0, 0x1040), (h, k, extra)):
            for i in range(8):
                self.set_flag(start + i, i < count)
        assert self.progress()['insignias'] == [(1 << n) - 1 for n in (h, k, extra)]

    def wins(self):
        return self.c.read16(self.c.read32(0x030052D0) + 0x9A)

    def prepare(self, total, wins):
        self.badges_at(min(8, max(0, total - 8)), max(0, total - 16), min(8, total))
        self.c.write16(self.c.read32(0x030052D0) + 0x9A, 0x6D40 | wins)
        self.set_var(0x40FF, 0x3FFF)
        self.set_var(0x40FE, 0)
        self.set_var(0x40E5, 0)

    def positions(self, sprite):
        c = self.c
        return [(c.read16(p+16)-7, c.read16(p+18)-7)
                for p in range(0x02001590, 0x02001590+16*36, 36)
                if c.read8(p) & 1 and c.read16(p+4) == sprite]

    def note(self, name, *, photo=False, **detail):
        if photo:
            image = Image.frombytes('RGBA', (240, 160), ctypes.string_at(self.c.image(), 240*160*4))
            image.convert('RGB').save(self.output / f'{name}.png')
        row = dict(caso=name, mapa=self.location(), pos=self.position(), heroi=self.var(0x405F),
                   origem=self.var(0x40FD), mascaras=self.progress()['insignias'], circuito=self.wins(),
                   reencontros=self.var(0x407F), rival=self.positions(CIRCUIT), guia=self.positions(GUIDE),
                   **detail)
        self.log['etapas'].append(row)
        (self.output/'run.json').write_text(json.dumps(self.log, indent=1) + '\n')

    def place(self, m, x, y):
        self.warp(divmod(m, 256), x, y+1)
        self.c.frames(100, 0)
        self.press(64, 1, 32)

    def restart(self, name):
        before = (self.progress(), self.wins(), self.var(0x407F), self.var(0x40FD))
        digest = self.save_continue(self.output / f'{name}.sav')
        self.c.frames(110, 0)
        assert self.unlocked() and before == (self.progress(), self.wins(), self.var(0x407F), self.var(0x40FD))
        self.note(name, photo=True, bateria=digest)

    def lose_hp(self):
        for i in range(6):
            self.c.write16(PARTY + 100*i + 86, int(i == 1))

    def duel(self, name, result):
        report = self.fight(name)
        self.note(name, treinador=report['treinador'], resultado=report['resultado'],
                  adversarios=[(m['especie'], m['nivel']) for m in report['adversarios']])
        assert report['resultado'] == result
        return report['treinador']


def gym(g, i, hint):
    title, _, inside, m, _, _, (x, y) = GYMS[i]
    g.place(m, x, y)
    before = (g.location(), g.position())
    assert ((x, y) in g.positions(GUIDE)) == bool(hint), (title, g.positions(GUIDE))
    if hint:
        g.press(64, 9, 104)
        if g.unlocked():
            g.press(1, 2, 90)
        actual = g.c.read16(0x02001506)
        g.note(f'{title}-{hint}', photo=i in (10, 23), pista=actual)
        assert not g.unlocked() and before == (g.location(), g.position()) and actual == hint, (title, actual)
        g.chat()
    else:
        g.press(64, 17, 140)
        if m == 0x2603:  # Na escada do Oak, virar à direita sobre o degrau.
            assert g.position() == (11, 6)
            g.press(16, 14, 180)
        g.note(f'{title}-livre', photo=i in (10, 23))
        assert g.location() == divmod(inside, 256), (title, g.location(), g.position())
        if not g.unlocked():
            g.chat()


def doors(g):
    assert len(GYMS) == len({(row[3], row[-1]) for row in GYMS}) == 24
    for hint in (33, 0):
        g.prepare(6, int(not hint))
        for var in (0x409D, 0x40A1):
            g.set_var(var, 0xC17F if not hint else 0)
        for i in range(len(GYMS)):
            gym(g, i, hint)


def street(g, name, occupied, won=False, reload=False):
    g.place(0x250A, 24, 15)
    for after in range(1 + reload):
        if after:
            g.restart(name + '-save')
        ids = sorted(int(i) for i in g.actors() if 1 <= int(i) <= 14)
        permitted = special(g, 0x76)
        alliance = special(g, 0x77)
        g.note(name + ('-continue' if after else ''), photo=not after, silph=permitted,
               giovanni=g.flag(SILPH), alianca=alliance, celadon=g.flag(0x183C),
               fuji=g.flag(0x19F5), rua=ids)
        assert g.flag(SILPH) == won and (permitted and not won) == occupied, name
        assert not alliance or won
        assert ids and all((i <= 8) == occupied for i in ids), (name, ids)


def saffron(g):
    assert not g.flag(SILPH) and not g.flag(0x1984)
    for name, h, k, celadon, fuji, occupied in (
            ('seis-mistas', 3, 3, True, True, False),
            ('antes', 6, 5, True, True, False),
            ('sem-celadon', 7, 0, False, True, False),
            ('sem-fuji', 7, 0, True, False, False),
            ('kanto', 0, 6, True, True, True),
            ('hoenn', 7, 0, True, True, True)):
        g.badges_at(h, k, 0)
        g.set_flag(0x183C, celadon)
        g.set_flag(0x19F5, fuji)
        street(g, name, occupied, reload=name in ('antes', 'hoenn'))
    g.heal()
    g.locate((35, 53), (3, 5))
    assert g.actors()['1'] == [2, 6] and not g.var(0x415C)
    g.walk(32)
    assert g.duel('rival-7f', 1) == 1188 and g.var(0x415C)
    g.heal()
    g.face((35, 51), (22, 20), 128)
    g.chat()
    assert g.flag(0x1984)
    street(g, 'abandono', True)
    g.face((35, 57), (5, 18))
    g.chat()
    assert g.flag(0x1A2B)
    for name, result in [('derrota', 2), ('vitoria', 1)]:
        if result == 2:
            g.lose_hp()
        else:
            g.heal()
            g.locate((35, 57), (5, 18))
        assert g.flag(0x1984) and g.flag(0x1A2B) and not g.flag(SILPH)
        for _ in range(5):
            if not g.unlocked():
                break
            g.walk(64)
        assert g.position() == (5, 15) and not g.unlocked()
        assert g.duel(name, result) == 1103
        street(g, 'apos-' + name, result == 2, won=result == 1, reload=True)
    g.badges_at(7, 1, 0)
    street(g, 'mais-uma', False, won=True)


def identities(g):
    from types import SimpleNamespace
    from story_rival_contract import ROLES, HERO_NAMES
    services = run_path(str(ROOT/'mods/hoenn/gen1-4-dewford-ivs/test_services.py'))['Services']
    # A rotina real de seleção atende as cenas locais e os dois visitantes.
    hero, region = g.var(0x405F), g.var(0x40FD)
    roles = tuple(services.native(SimpleNamespace(c=g.c, run=g), 0x0817914C, i) for i in range(3))
    assert roles == ROLES[hero, region], (hero, region, roles)
    g.log['papeis'] = [HERO_NAMES[n] for n in roles]


def matrix(g):
    identities(g)
    assert g.badges() == 0
    for title, m, (x, y), approach, _ in build['SITES']:
        g.locate(divmod(m, 256), approach)
        assert not g.positions(CIRCUIT)
        g.note('porto-' + title, photo=g.var(0x405F) == 2 and g.var(0x40FD) == 1)
    for total, mask, active in ((0, 0, None), (6, 0, 0), (10, 1, 1), (14, 3, 2),
                                (17, 7, 3), (17, 15, None), (17, 10, 0)):
        g.prepare(total, mask)
        for i, (m, x, y) in enumerate(STOPS):
            g.place(m, x, y)
            expected = [(x, y)] if active == i else []
            assert g.positions(CIRCUIT) == expected, (total, mask, m, g.actors())
            g.note(f'marco-{total}-{mask}-{i}', photo=i == active and mask != 10)
            if not expected:
                g.press(64, 10, 24)
                assert g.position() == (x, y), (m, g.position())
        assert g.wins() == 0x6D40 | mask
    # Salvar com vitórias fora de ordem. A próxima parada ainda é Circuit.
    g.place(*STOPS[0])
    g.restart('retorno')
    assert g.positions(CIRCUIT) == [STOPS[0][1:]]
    g.press(64, 1, 20)
    g.press(1, 2, 100)
    name = g.log['papeis'][1]
    expected = bytes(0xBB + ord(ch)-ord('A') for ch in name) + b'\xff'
    assert bytes(g.c.read8(0x0203B4A8 + i) for i in range(len(expected))) == expected
    g.note('desafio', photo=True, nome=name)


def circuit(g):
    identities(g)
    assert g.var(0x405F) == 1 and g.var(0x40FD) == 0
    g.prepare(6, 0)
    g.set_var(0x409D, 0xC17F)
    g.set_var(0x40A1, 0xC1FF)
    for i, (total, stop) in enumerate(zip(MARKS, STOPS)):
        g.badges_at(min(8, total-6), max(0, total-14), 6)
        assert g.badges() == total
        before = 0x6D40 | ((1 << i)-1)
        assert g.wins() == before
        if i == 2:
            # O resgate regional tem prioridade sobre Rune Isle.
            gym(g, 23, 24)
            g.set_var(0x40E5, 4)
            g.set_var(0x409B, 8)
        gym(g, 23, 33+i)
        g.place(*stop)
        assert g.positions(CIRCUIT) == [stop[1:]]
        g.note(f'antes-{total}', photo=True)
        if i == 0:
            g.place(*STOPS[1])
            assert not g.positions(CIRCUIT)
            g.place(*stop)
            assert g.positions(CIRCUIT) == [stop[1:]]
        if i == 1:
            g.lose_hp()
            g.press(1, 2, 90)
            assert g.duel('derrota', 2) == 1305 and g.wins() == before
            gym(g, 23, 34)
            g.place(*stop)
            g.restart('derrota-continue')
            assert g.positions(CIRCUIT) == [stop[1:]]
            g.press(64, 1, 32)
        g.press(1, 2, 90)
        assert g.duel(f'luta-{total}', 1) == 1304+i
        assert g.wins() == before | (1 << i) and not g.positions(CIRCUIT)
        g.restart(f'vitoria-{total}')
        assert not g.positions(CIRCUIT)
        g.press(64, 10, 24)
        assert g.position() == stop[1:]
        gym(g, 23, 0)
        g.heal()


def reunions(g):
    from build_gen1_4_rival_reunions import STOPS as meetings
    g.prepare(19, 15)
    for var, value in [(0x409D, 0xC17F), (0x40A1, 0xC1FF), (0x40E5, 4),
                       (0x409B, 8), (0x407F, 0x6D60)]:
        g.set_var(var, value)
    for i, (_, m, tile, approach, total, slot, *_) in enumerate(meetings):
        g.badges_at(8, total-16, 8)
        if i == 1:
            g.set_var(0x40FF, 0x268D)
            gym(g, 23, 28)
            g.set_var(0x40FF, 0x368D)
        gym(g, 23, 48+i)
        g.heal()
        g.locate(divmod(m, 256), approach)
        g.press((16, 128, 32)[i], 1, 18)
        token = 0x3EFB if slot == 2 else 0x3EFC
        assert g.positions(token) == [tile] and not g.positions(CIRCUIT)
        g.note(f'antes-{total}', photo=True, local=g.positions(token))
        g.press(1, 2, 60)
        assert g.duel(f'luta-{total}', 1) == (1325, 1324, 1326)[i]
        assert g.var(0x407F) == 0x6D60 | ((2 << i)-1) and g.wins() == 0x6D4F
        g.restart(f'vitoria-{total}')
        gym(g, 23, 0)


def compare(g, old):
    """O mesmo progresso nas duas praias. Antes, ambas recebiam o mesmo rival."""
    from build_gen1_4_rival_reunions import STOPS as meetings
    identities(g)
    for total, wins in [(21, 3), (21, 0), (21, 4), (21, 7), (20, 1), (19, 0), (18, 0)]:
        g.prepare(total, 15)
        g.set_var(0x407F, 0x6D60 | wins)
        for i in (0, 2):
            title, m, tile, approach, _, _, *_ = meetings[i]
            g.locate(divmod(m, 256), approach)
            key = (16, 128, 32)[i]
            g.press(key, 1, 22)
            active = g.positions(0x3EFC)
            tag = f'{total}-{wins}-{title}'
            g.note(tag, photo=total == 21 and wins in (0, 3), local=active)
            if old:
                visible = total >= (19+i)
            else:
                moved = total >= 21 and bool(wins & 1)
                visible = total >= 19 and moved == (i == 2)
            assert active == ([tile] if visible else []), (tag, active)
            if not old and total == 21 and wins == 3:
                g.restart(tag + '-continue')
                assert g.positions(0x3EFC) == active
            if not visible:
                g.press(key, 10, 25)
                assert g.position() == tile, (tag, g.position())
        assert g.var(0x407F) == 0x6D60 | wins


def archive(out, target):
    with ZipFile(target, 'w', ZIP_DEFLATED) as z:
        for path in sorted(out.rglob('*')):
            if path.name == 'run.json' or path.suffix == '.png':
                z.write(path, path.relative_to(out))


def main():
    if not __debug__:
        raise RuntimeError('Execute sem -O para manter as verificações')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bridge', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('edition', choices=('Normal', 'Hard'))
    parser.add_argument('--completo', action='store_true', help='Inclui a revisão prévia do #364')
    args = parser.parse_args()
    ed = args.edition
    lib = ctypes.CDLL(str(args.bridge.resolve()))
    lib.image.restype = ctypes.c_void_p
    lib.read32.restype = ctypes.c_uint32
    here = ROOT / 'mods/hoenn/gen1-4-reencontro-unico'
    mod = run_path(str(here/'montar.py'))
    out = args.output.resolve() / ed
    out.mkdir(parents=True, exist_ok=False)
    file = f'Pokemon-Journey-Gen1-4-{ed}.gba'
    source = out / 'base'
    source.mkdir()
    (source/file).write_bytes(mod['parent']((ROOT/'roms'/file).read_bytes(), ed))

    def run(name, case, opening=None, old=True):
        print(ed, name, flush=True)
        try:
            game = Trial(lib, ed, out/name, opening, source if old else ROOT/'roms')
            case(game)
        finally:
            lib.stop()

    if args.completo:
        run('saffron', saffron, 'A/vinteum/reencontro-2.sav')
        run('acessos', doors, '02/2.sav')
        run('circuito', circuit)
        for origin in ('02', '10', '18'):
            for hero in (2, 1, 3, 4):
                run(f'perfis/{origin}-{hero}', matrix, f'{origin}/{hero}.sav')
        run('reencontros', reunions)
    run('antes', lambda g: compare(g, True))
    run('depois', lambda g: compare(g, False), old=False)
    run('finais', reunions, old=False)
    archive(out, out.with_suffix('.zip'))


if __name__ == '__main__':
    main()
