"""Play the two ends of E and its remaining route, then reopen an old Surf save."""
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


def run(source, library, battery, output):
    output.mkdir(exist_ok=True, parents=True)
    view = Source(source)
    marker = json.loads((source / '.journey-atlas-approved-routes').read_bytes())
    previous = json.loads((source / '.journey-atlas-surf-layout').read_bytes())
    names = {g[0] for g in TRIP}
    ns = bootstrap(source, library, output, names)
    bumps = []
    visits = []
    try:
        for trainer in previous['surf_trainer_redesign']['trainers']:
            if trainer['map'] in names:
                ns['rawflag'](trainer['flag'], True)
        for start, dx, key in ((WEST, 1, 16), (EAST, -1, 32)):
            place(ns, start, 10, surfing=True)
            x, y = start[1] + dx, start[2]
            word = view.word(start[0], x, y)
            assert word & 0xc00
            assert ns['native']('MapGridGetMetatileIdAt', x + 7, y + 7) == word & 1023
            assert ns['native']('MapGridGetCollisionAt', x + 7, y + 7) == (word >> 10) & 3
            ns['step'](90, key)
            ns['step'](30)
            assert state(ns) == start and ns['player_state']()['surfing']
            ns['picture']('west' if dx == 1 else 'east')
            bumps.append(dict(start=start, target=(start[0], x, y), word=word, frames=90))
        place(ns, TRIP[0], 10, surfing=True)
        for goal in TRIP[1:] + TRIP[-2::-1]:
            ns['walk'](goal)
            assert state(ns) == goal and ns['player_state']()['surfing']
            visits.append(state(ns))
        capture_atlas(ns)
    finally:
        close(ns)
    moved, = [r[3:] for r in marker['save_moves'] if tuple(r[:3]) == ORIGIN]
    saved = output / 'v10.sav'
    boots = []
    for folder, original, target in [('first', battery, saved), ('second', saved, None)]:
        boot = cold_boot(source, library, output / folder, original, target, expected_geometry_version=10)
        last = boot['runs'][-1]
        packed = view.identities[moved[0]]
        assert last['field_map'] == [packed >> 8, packed & 255] and last['player_tile'] == moved[1:]
        assert last['player_surfing'] and last['player_elevation'] == 1
        boots.append({k: last[k] for k in ('field_map','player_tile','geometry_version','player_surfing','player_elevation')})
    report = dict(rom_sha256=sha(source/'pokeemerald.gba'), elf_sha256=sha(source/'pokeemerald.elf'),
                  marker_sha256=sha(source/'.journey-atlas-approved-routes'), old_battery_sha256=sha(battery),
                  battery_sha256=sha(saved), old_position=ORIGIN, new_position=moved, continues=boots,
                  reef=bumps, trips=visits, captures={p.name: sha(p) for p in sorted(output.glob('*.png'))})
    (output/'navigation.json').write_text(json.dumps(report, indent=2) + '\n')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('source', 'library', 'battery', 'output'):
        parser.add_argument('--' + arg, type=Path, required=True)
    run(**vars(parser.parse_args()))
