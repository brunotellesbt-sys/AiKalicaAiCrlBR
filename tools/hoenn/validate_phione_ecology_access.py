"""Find Gen 1–4 wild families on campaign saves and in conditional habitats."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

from validate_phione_daycare import DaycareRun, ROOT
from validate_atlas_final_source import constants

CAMPAIGN = {
    'kanto-1': ('Route1_Frlg', (9, 32), 0, (), 32,
                '3f8c485afd5b85e4cc9f5e27c05caf94a0d599dab47886e1d6892e2101808caa'),
    'hoenn-103': ('Route103', (10, 4), 0, ((16, 44), (64, 30)), 32,
                  'dea6e174d911a136319d8cb177eb484efcb28c9c5be6979b179c4cf844fa8f6f'),
    'hoenn-116': ('Route116', (12, 4), 1, ((32, 16), (128, 64)), 16,
                  '5222e88cfc740605938a89ed3db7e49b9b503db6eccec0471c4435a5e5742dbb'),
}

def walk_to_encounter(run, frames, released, intro, allowed, first=16):
    directions = (first, 32 if first == 16 else 16)
    for i in range(250):
        if run.callback() == 'BattleMainCB2':
            break
        run.frames(frames, directions[i % 2])
        run.frames(released)
    assert run.callback() == 'BattleMainCB2', (run.position(), run.callback())
    run.frames(intro)
    wild = run.mon(run.symbols['gParties'] + 6 * run.mon_size)
    assert wild and wild[0] in allowed
    run.picture('encontro')
    return wild[0]


def campaign(run, battery, case):
    map_name, pos, badges, route, first, expected_sha = CAMPAIGN[case]
    assert hashlib.sha256(battery.read_bytes()).hexdigest() == expected_sha
    map_id = run.ns['map_id'](map_name)
    assert run.ns['location']() == map_id and run.position() == pos
    assert run.ns['native']('JourneyTotalBadgeCount') == badges
    run.picture('partida')
    census = ROOT / 'mods/hoenn/phione-egg/ecologia/censo-local.json.gz'
    rows = json.loads(gzip.decompress(census.read_bytes()))['map_areas']
    species, = [row['species']['493'] for row in rows if row['map'] == map_name and row['field'] == 'land_mons']
    for key, frames in route:
        if run.callback() == 'BattleMainCB2':
            break
        run.frames(frames, key)
        run.frames(6)
    caught = walk_to_encounter(run, 48, 6, 230, species, first)
    assert run.ns['location']() == map_id
    return dict(mapa=map_name, especie=caught, insignias=badges, save_sha256=expected_sha,
                especies_censo=species, posicao_inicial=pos)


def seafloor(run, source, badges=None):
    run.ns['warp']('SeafloorCavern_Entrance', 10, 3)
    target = None
    if badges is not None:
        offset = '__builtin_offsetof(struct SaveBlock1,flags)'
        values, _ = constants(source, [offset, 'FLAG_BADGE01_GET', 'FLAG_KANTO_BADGE01_GET'])
        base = run.ns['save']() + values[offset]
        banks = [values['FLAG_BADGE01_GET'], values['FLAG_KANTO_BADGE01_GET']]
        for i in range(16):
            flag = banks[i // 8] + i % 8
            addr, mask = base + flag // 8, 1 << (flag % 8)
            prior = run.read8(addr)
            run.lib.write8(addr, prior | mask if i < badges else prior & ~mask)
        target = 153 if badges == 6 else 154
    battery = run.save('entrada.sav')
    for attempt in range(1, 17):
        run.cold(battery)
        if badges is not None:
            assert run.ns['native']('JourneyWildPhase') == badges // 6
        run.picture('entrada')
        run.frames(attempt - 1)
        run.frames(48, 64)
        run.frames(100)
        assert run.ns['location']() == run.ns['map_id']('SeafloorCavern_Room1')
        run.picture('sala-1')
        species = walk_to_encounter(run, 75, 8, 220, (152, 153, 154))
        if target is None or species == target:
            break
    else:
        raise AssertionError(('Encounter not seen', target))
    return dict(origem='SeafloorCavern_Entrance', mapa_batalha='SeafloorCavern_Room1',
                especie=species, insignias_regionais_preparadas=badges, tentativas=attempt)


def mirage(run, source):
    fields, _ = constants(source, ['VAR_MIRAGE_RND_H', '__builtin_offsetof(struct MapHeader,mapLayout)'])
    daily = run.party()[0][2] & 0xffff
    run.ns['native']('VarSet', fields['VAR_MIRAGE_RND_H'], daily)
    assert run.ns['native']('IsMirageIslandPresent')
    run.ns['warp']('Route130', 42, 5)
    run.cold(run.save('ilha.sav'))
    layout = run.read32(run.symbols['gMapHeader'] + fields['__builtin_offsetof(struct MapHeader,mapLayout)'])
    assert layout == run.symbols['Route130_MirageIsland_Layout']
    run.picture('mirage')
    return dict(origem='Route130', layout='Route130_MirageIsland_Layout', valor_diario_preparado=daily,
                especie=walk_to_encounter(run, 60, 4, 230, (333, 334)))


def celadon(run):
    run.ns['warp']('CeladonCity_Frlg', 25, 21)
    run.ns['native']('SetPlayerAvatarTransitionFlags', 8)
    run.frames(60)
    run.cold(run.save('lago.sav'))
    assert run.read8(run.symbols['gPlayerAvatar']) & 8
    assert run.ns['location']() == run.ns['map_id']('CeladonCity_Frlg')
    run.picture('lago')
    return dict(mapa='CeladonCity_Frlg', terreno='Surf', posicao_inicial=[25, 21],
                especie=walk_to_encounter(run, 60, 4, 230, (283,)))


def validate(source, library, rom, battery, output, case='seafloor'):
    run = DaycareRun(source, library, rom, output)
    try:
        run.cold(battery)
        if case in CAMPAIGN:
            result = campaign(run, battery, case)
        elif case == 'mirage':
            result = mirage(run, source)
        elif case == 'celadon':
            result = celadon(run)
        else:
            badges = {'seafloor-6': 6, 'seafloor-12': 12}.get(case)
            result = seafloor(run, source, badges)
        result.update(rom_sha256=hashlib.sha256(rom.read_bytes()).hexdigest(), encontro_forcado=False)
        (output / 'acesso.json').write_text(json.dumps(result, indent=2) + '\n')
    finally:
        run.lib.stop()


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ('source', 'library', 'rom', 'battery', 'output'):
        cli.add_argument('--' + name, type=Path, required=True)
    cli.add_argument('--case', choices=('seafloor', 'seafloor-6', 'seafloor-12', 'mirage', 'celadon', *CAMPAIGN), default='seafloor')
    args = cli.parse_args()
    validate(args.source.resolve(), args.library.resolve(), args.rom.resolve(), args.battery, args.output.resolve(), args.case)
