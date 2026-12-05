"""Play the surviving passages and reopen saves from all three closed branches."""
import argparse
import json
from pathlib import Path

from atlas_surf_source import Source
from validate_atlas_route_pruning_native import bootstrap, close, cold_boot, place, sha, state

# Native map-local coordinates. The west fork has two exits after the cut.
WEST = ('JourneyAtlasSea187', 6, 4)
EAST = ('JourneyAtlasScene028', 15, 18)
TRIP = [('JourneyAtlasSea187', 4, 20), ('JourneyAtlasSea170', 4, 2),
        ('JourneyAtlasScene028', 18, 2), EAST]
A_TRIP = [('JourneyAtlasSea101', 12, 12), ('JourneyAtlasSea101', 12, 28),
          ('JourneyAtlasScene015', 30, 37), ('JourneyAtlasScene015', 20, 31),
          ('JourneyAtlasScene015', 20, 30)]
B_TRIP = [('JourneyAtlasSea300', 4, 4), ('JourneyAtlasSea300', 20, 4), ('JourneyAtlasSea300', 20, 20)]
BARRIERS = [
    ('A-west', ('JourneyAtlasSea101',14,12), 1,0,16),
    ('A-south', ('JourneyAtlasScene015',27,34), 0,-1,64),
    ('A-north-shore', ('JourneyAtlasScene015',21,17), 0,1,128),
    ('A-east-shore', ('JourneyAtlasScene015',33,25), -1,0,32),
    ('A-island', ('JourneyAtlasScene015',26,29), 1,0,16),
    ('B-north', ('JourneyAtlasSea300',4,6), 0,1,128),
    ('B-east', ('JourneyAtlasSea300',17,20), -1,0,32),
    ('E-west', WEST, 1,0,16), ('E-east', EAST, -1,0,32),
]
ORIGIN = ('JourneyAtlasScene028', 2, 18)


def capture_atlas(ns):
    lib, symbols, press, step = (ns[key] for key in ('lib', 's', 'press', 'step'))
    press(8)
    step(90)
    count = lib.read8(symbols['sNumStartMenuActions'])
    actions = [lib.read8(symbols['sCurrentStartMenuActions'] + i) for i in range(count)]
    index, = [i for i, action in enumerate(actions)
              if lib.read32(symbols['sStartMenuItems'] + action * 8 + 4) & ~1 == symbols['StartMenuWorldMapCallback']]
    for _ in range(count):
        if lib.read8(symbols['sStartMenuCursorPos']) == index:
            break
        press(128)
    assert lib.read8(symbols['sStartMenuCursorPos']) == index
    press(1)
    step(100)
    assert lib.read32(symbols['gMain'] + 4) & ~1 == symbols['CB2_JourneyWorldMap']
    pointer = lib.read32(symbols['sJourneyWorldMap'])
    assert pointer and lib.read8(pointer + 2062) == 0
    ns['picture']('atlas-1x')
    press(256)
    step(30)
    assert lib.read8(pointer + 2062) == 1
    ns['picture']('atlas-2x')


def record_connections(ns):
    """Read the same physical tiles from the neighbor apron and its own camera."""
    choose = ns['next_key']
    firmware = ns['lib']
    grid = ns['s']['gBackupMapLayout']
    pending = None
    crossings = []

    def window(x, y, offsets):
        width, height, pointer = (firmware.read32(grid + k) for k in (0, 4, 8))
        assert pointer and width > 0 and height > 0
        words = []
        for dx, dy in offsets:
            col, row = x + dx + 7, y + dy + 7
            assert 0 <= col < width and 0 <= row < height
            words.append(firmware.read16(pointer + 2 * (row * width + col)))
        return words

    def next_key(goal):
        nonlocal pending
        key = choose(goal)
        if key not in (16, 32, 64, 128):
            return key
        name, x, y = state(ns)
        width, height, _ = ns['blocks'][name]
        dx, dy = {16: (1, 0), 32: (-1, 0), 64: (0, -1), 128: (0, 1)}[key]
        if 0 <= x + dx < width and 0 <= y + dy < height:
            return key
        entry = ns['connection_step'](name, x, y, key)
        if entry is None:
            return key
        target, tx, ty = entry
        tw, th, _ = ns['blocks'][target]
        offsets = [(i,j) for j in range(-2,3) for i in range(-2,3)
                   if 0 <= tx+i < tw and 0 <= ty+j < th]
        stem = f'divisa-{len(crossings) + 1}'
        pending = dict(source=[name,x,y], entry=list(entry), offsets=offsets,
                       before=window(x+dx, y+dy, offsets), frame=stem)
        ns['picture'](stem+'-antes')
        return key

    def observe(before, after):
        nonlocal pending
        if before[0] == after[0]:
            return
        assert pending is not None and list(before) == pending['source']
        target, x, y = pending['entry']
        assert after[0] == target
        pending['after'] = window(x, y, pending['offsets'])
        assert pending['before'] == pending['after'], pending
        ns['picture'](pending['frame']+'-depois')
        crossings.append(pending)
        pending = None

    ns['next_key'], ns['walk_observer'] = next_key, observe
    return crossings


def run(source, library, battery, output, migration=None):
    output.mkdir(exist_ok=True, parents=True)
    view = Source(source)
    migration = migration or source / '.journey-atlas-approved-routes'
    marker = json.loads(migration.read_bytes())
    previous = json.loads((source / '.journey-atlas-surf-layout').read_bytes())
    names = {g[0] for g in A_TRIP + B_TRIP + TRIP} | {'JourneyAtlasSea107'}
    ns = bootstrap(source, library, output, names)
    bumps = []
    visits = []
    try:
        for trainer in previous['surf_trainer_redesign']['trainers']:
            if trainer['map'] in names:
                ns['rawflag'](trainer['flag'], True)
        for label, start, dx, dy, key in BARRIERS:
            place(ns, start, 10, surfing=True)
            x, y = start[1] + dx, start[2] + dy
            word = view.word(start[0], x, y)
            assert word & 0xc00
            assert ns['native']('MapGridGetMetatileIdAt', x + 7, y + 7) == word & 1023
            assert ns['native']('MapGridGetCollisionAt', x + 7, y + 7) == (word >> 10) & 3
            ns['step'](90, key)
            ns['step'](30)
            assert state(ns) == start and ns['player_state']()['surfing']
            ns['picture'](label)
            bumps.append(dict(lane=label, start=start, target=(start[0], x, y), word=word, frames=90))
        crossings = record_connections(ns)
        for departure, *rest in (A_TRIP, B_TRIP, TRIP):
            place(ns, departure, 10, surfing=True)
            for goal in rest + [departure, *rest][-2::-1]:
                ns['walk'](goal)
                assert state(ns) == goal
                assert ns['player_state']()['surfing'] == (goal != A_TRIP[-1])
                if goal == A_TRIP[-1]:
                    ns['step'](90)
                    landing = ns['player_state']()
                    lib, symbols = ns['lib'], ns['s']
                    player = lib.read8(symbols['gPlayerAvatar'] + 5)
                    sprites = (symbols['gSprites'] + 68*i for i in range(64))
                    landing['active_surf_blobs'] = sum(
                        bool(lib.read8(sprite+0x3e) & 1)
                        and (lib.read32(sprite+0x1c) & ~1) == symbols['UpdateSurfBlobFieldEffect']
                        and lib.read16(sprite+0x32) == player for sprite in sprites)
                    assert not landing['surfing'] and landing['active_surf_blobs'] == 0, landing
                    assert landing['elevation'] == landing['tile_elevation'] == 3, landing
                    assert landing['object_visible'] and landing['sprite_visible']
                    ns['picture']('ilha-A')
                visits.append(state(ns))
        capture_atlas(ns)
    finally:
        close(ns)
    saves = {}
    for lane, origin in [('A', ('JourneyAtlasSea107', 4, 4)), ('B', ('JourneyAtlasSea300', 4, 12)), ('E', ORIGIN)]:
        moved, = [r[3:] for r in marker['save_moves'] if tuple(r[:3]) == origin]
        old = battery if lane == 'E' else battery.with_name(f'v9-{lane}.sav')
        saved = output / f'v10-{lane}.sav'
        boots = []
        for step, original, target in [('first', old, saved), ('second', saved, None)]:
            boot = cold_boot(source, library, output / f'{lane}-{step}', original, target, expected_geometry_version=10)
            last = boot['runs'][-1]
            packed = view.identities[moved[0]]
            assert last['field_map'] == [packed >> 8, packed & 255] and last['player_tile'] == moved[1:]
            assert last['player_surfing'] and last['player_elevation'] == 1
            boots.append({k: last[k] for k in ('field_map','player_tile','geometry_version','player_surfing','player_elevation')})
        saves[lane] = dict(old_position=origin, new_position=moved, old_battery_sha256=sha(old),
                           battery_sha256=sha(saved), continues=boots)
    report = dict(rom_sha256=sha(source/'pokeemerald.gba'), elf_sha256=sha(source/'pokeemerald.elf'),
                  marker_sha256=sha(migration), saves=saves,
                  reef=bumps, trips=visits, landing=landing, crossings=crossings, captures={p.name: sha(p) for p in sorted(output.glob('*.png'))})
    (output/'navigation.json').write_text(json.dumps(report, indent=2) + '\n')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('source', 'library', 'battery', 'output'):
        parser.add_argument('--' + arg, type=Path, required=True)
    parser.add_argument('--migration', type=Path, help='explicit migration record for a combined build')
    run(**vars(parser.parse_args()))
