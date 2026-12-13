"""Observe wild Surf battles in the marked Atlas square at two badge counts."""
import json
from pathlib import Path
import struct
import sys
import tempfile

from campanha import MOON, ROOT, bridge
from percorrer import BUTTONS, Run, digest, grid_word, image, profile, symbols


def regional_badges(game):
    # First eight flags of each regional bank read by JourneyWildPhase.
    return [sum(game.flag(base+i) for i in range(8)) for base in (0x1ab0, 0x500+1622+7)]


def field(game, table):
    x, y = game.position()
    assert game.location() == MOON and x == 34 and 39 <= y <= 42
    assert game.var(0x40dc) == 13 and game.unlocked()
    assert game.c.read8(table['gPlayerAvatar'][0]) & 31 == 8
    assert grid_word(game.c, x, y) == 0x112b
    return x, y


def run_away(game, table, frame):
    core = game.c
    action = table['gActionSelectionCursor'][0]
    controller = table['gBattlerControllerFuncs'][0]
    # This ELF contains three local functions named HandleInputChooseAction.
    # The player's handler follows PlayerHandleChooseAction.
    start, size = table['PlayerHandleChooseAction']
    ready = (start + size) | 1
    assert ready == 0x0805ed8d
    for _ in range(800):
        if game.unlocked():
            return
        if core.read32(controller) == ready:
            cursor = core.read8(action)
            game.press([16, 128, 16, 1][cursor], wait=97 if cursor == 3 else 12)
        else:
            game.press(2, wait=10)
    image(core).save(frame.with_suffix('.error.png'))
    raise AssertionError(('Unable to flee', game.location(), hex(core.read32(controller))))


def probe(game, table, ed, out, species):
    core = game.c
    start = field(game, table)
    badges = regional_badges(game)
    assert badges == ([1, 1] if species == 456 else [8, 8])
    repel = game.var(0x4021)
    callback = table['gMain'][0] + 4
    battle = table['BattleMainCB2'][0] | 1
    mons, size = table['gBattleMons']
    assert size == 4*140
    steps = [start]
    for n in range(600):
        x, y = steps[-1]
        direction = 'up' if n % 6 < 3 else 'down'
        for _ in range(6):
            core.frames(4, BUTTONS[direction])
            if game.position() != (x, y):
                break
        core.frames(18, 0)
        # A wild battle can start on a turn before the avatar advances a square.
        for _ in range(60):
            if game.unlocked() or core.read32(callback) == battle:
                break
            core.frames(20, 0)
        if core.read32(callback) == battle:
            core.frames(640, 0)
            assert core.read32(callback) == battle and game.location() == MOON
            assert core.read8(table['gBattlersCount'][0]) == 2
            flags = core.read32(table['gBattleTypeFlags'][0])
            opponent = core.read16(mons + size//4)
            assert flags == 4 and opponent == species and game.var(0x4021) == 0
            frame = out/f'{ed}-{species}.png'
            image(core).save(frame)
            run_away(game, table, frame)
            result = core.read8(table['gBattleOutcome'][0])
            assert result == 4 and regional_badges(game) == badges
            end = field(game, table)
            assert end in ((x, y), (x, y+(-1 if direction == 'up' else 1)))
            core.frames(64, 0)
            assert field(game, table) == end
            back = out/f'{ed}-{species}-surf.png'
            image(core).save(back)
            return dict(badges=badges, initial_repel=repel, steps=steps, last_input=direction,
                        map=MOON, opponent=opponent, flags=flags, outcome=result, end=end,
                        frames={p.name: digest(p) for p in (frame, back)})
        if not game.unlocked():
            game.resume_walk()  # e.g. the Repel expiry message
        point = field(game, table)
        assert point == (x, y+(-1 if direction == 'up' else 1)), (n, (x, y), point)
        steps.append(point)
    raise AssertionError('No wild battle in the marked square')


def record(source, base, library, ed, folder, out):
    out.mkdir(parents=True, exist_ok=True)
    table = symbols(source)
    core = bridge(library)
    proof = json.loads((folder/'percurso.json').read_bytes())
    assert proof['elf'] == digest(source/'pokeemerald.elf') and proof['edition'] == ed
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        profile(source, base, ed, table, tmp)
        rom = tmp/'pokeemerald.gba'
        assert digest(rom) == proof['rom']
        data = rom.read_bytes()
        groups, size = table['sJourneyAtlasEcologyGroups']
        owners, length = table['sJourneyAtlasEcologyOwners96']
        assert size == 97*8 and length == 7*2
        ptr, count = struct.unpack_from('<IB', data, groups-0x08000000+96*8)
        assert (ptr, count) == (owners, 7)
        owner = struct.unpack_from('<H', data, ptr-0x08000000+6*2)[0] - 1
        assert owner == (76 << 8 | 18)
        report = dict(edition=ed, rom=proof['rom'], elf=proof['elf'], owner=divmod(owner, 256), cases=[])
        early = ROOT/'Aqui/provas-ia2-gen1-4'/f'Route106-Luffy1-{ed}-atalho.sav'
        for species, seed in ((456, early), (457, folder/'curva.sav')):
            game = Run(core, rom, seed, tmp, table['CB2_Overworld'][0] | 1)
            try:
                if species == 456:
                    # Only this early-game encounter uses a prepared starting point.
                    game.warp(MOON, 34, 42)
                    core.frames(80, 0)
                case = probe(game, table, ed, out, species)
                report['cases'].append(dict(case, seed=digest(seed), placed=species == 456))
                print(ed, species, len(case['steps'])-1, case['end'], flush=True)
            finally:
                core.stop()
    (out/f'{ed}.json').write_text(json.dumps(report, separators=(',', ':'))+'\n')


if __name__ == '__main__':
    source, base, library, ed, folder, out = sys.argv[1:]
    record(Path(source), Path(base), Path(library), ed, Path(folder), Path(out))
