"""Check old batteries, the chamber and the real Pokédex AREA screen in mGBA."""
import argparse
import hashlib
import json
from pathlib import Path

from validate_phione_daycare import DaycareRun, ROOT


def chamber_actor(run, species):
    # Both individual rooms have one native chamber object (local ID 1).
    for i in range(16):
        address = run.symbols['gObjectEvents'] + 36 * i
        if run.read8(address) & 1 and run.read8(address + 8) == 1:
            graphics = run.lib.read16(address + 4)
            if graphics == run.mon_graphics + species:
                return True
    return False


def make_legacy(source, library, rom, battery, output):
    run = DaycareRun(source, library, rom, output)
    try:
        from validate_atlas_final_source import constants
        run.mon_graphics = constants(source, ['OBJ_EVENT_MON'])[0]['OBJ_EVENT_MON']
        run.cold(battery)
        run.ns['warp']('JourneyLegendRoom0489', 5, 8)
        assert chamber_actor(run, 489)
        run.picture('camara-antes')
        run.save('camara-antiga.sav')
        run.setup(battery, (489, 132))
        run.deposit((489, 132))
        run.walk_until(run.pending, 2200)
        assert run.pending()
        run.save('pendente-antigo.sav')
    finally:
        run.lib.stop()


def open_dex_area(run, source, national):
    from validate_atlas_final_source import constants
    s, lib = run.symbols, run.lib
    # Preselect the registered entry in the live list, then operate the normal Dex UI.
    # The viewer can trim leading unseen species; obtain the real index from its list.
    run.press(8)
    run.frames(90)
    actions = [run.read8(s['sCurrentStartMenuActions'] + i) for i in range(run.read8(s['sNumStartMenuActions']))]
    index = next(i for i, action in enumerate(actions)
                 if run.read32(s['sStartMenuItems'] + action * 8 + 4) & ~1 == s['StartMenuPokedexCallback'])
    for _ in range(12):
        if run.read8(s['sStartMenuCursorPos']) == index:
            break
        run.press(128)
    run.press()
    run.frames(400)
    view = run.read32(s['sPokedexView'])
    assert view
    nat_count = constants(source, ['NATIONAL_DEX_COUNT'])[0]['NATIONAL_DEX_COUNT']
    count_address = view + (nat_count + 1) * 4
    found = [i for i in range(lib.read16(count_address)) if lib.read16(view + i * 4) == national]
    assert len(found) == 1, ('Missing registered species in list', national, lib.read16(count_address))
    lib.write16(count_address + 2, found[0])
    for _ in range(35):
        if run.read32(s['sWorldDex']):
            break
        run.press()
    run.frames(120)
    area = run.read32(s['sWorldDex'])
    assert area
    return area


def verify_world(source, library, rom, hatched, output):
    from validate_atlas_final_source import constants
    run = DaycareRun(source, library, rom, output)
    s, lib = run.symbols, run.lib
    native = run.ns['native']
    try:
        run.mon_graphics = constants(source, ['OBJ_EVENT_MON'])[0]['OBJ_EVENT_MON']
        run.cold(output / 'camara-antiga.sav')
        assert run.ns['location']() == run.ns['map_id']('JourneyLegendRoom0489')
        assert not chamber_actor(run, 489)
        run.picture('camara-depois')
        run.go(7, 7)
        run.go(7, 4)
        run.frames(40, 64)
        run.frames(120)
        assert run.ns['location']() == run.ns['map_id']('JourneySanctuaryMares')
        room = json.loads((source / 'data/maps/JourneyLegendRoom0490/map.json').read_text())
        actor = next(obj for obj in room['object_events'] if obj['script'] == 'JourneySanctuary_490')
        run.ns['warp']('JourneyLegendRoom0490', actor['x'], actor['y'] + 1)
        assert chamber_actor(run, 490)
        run.picture('camara-manaphy')

        run.cold(output / 'pendente-antigo.sav')
        assert run.pending() and [m[0] for m in run.parents()] == [489, 132]
        native('GetDaycareState')
        assert not run.pending() and native('GetDaycareCompatibilityScore', run.daycare()) == 0
        assert [m[0] for m in run.parents()] == [489, 132]
        run.cold(run.save('pendente-convertido.sav'))
        assert not run.pending() and [m[0] for m in run.parents()] == [489, 132]

        run.cold(hatched)
        assert run.party()[-1][:2] == (489, False) and lib.read16(s['gJourneyBuildRules']) == 493
        catalog = json.loads((ROOT / 'tools/hoenn/catalog_metadata.json').read_text())
        counts = {}
        for number, species in catalog['canonical_species'].items():
            count = native('JourneyWorldDexLocationCount', species)
            assert bool(native('JourneySpeciesAllowed', species)) == (int(number) <= 493)
            assert bool(count) == (int(number) <= 493 and int(number) != 489), (number, count)
            counts[number] = count
        area = open_dex_area(run, source, 489)
        assert area and lib.read16(area + 4) == 489 and run.read8(area + 38) == 0
        run.picture('pokedex-phione')
        run.press(2)
        run.frames(200)
        assert not run.read32(s['sWorldDex'])
        result = dict(rom_sha256=hashlib.sha256(rom.read_bytes()).hexdigest(),
                      especies_auditadas=len(counts), marcadores_phione=counts['489'], marcadores_manaphy=counts['490'],
                      marcadores_por_numero=counts, saida_da_camara=True, manaphy_visivel=True,
                      ovo_antigo_incompativel_descartado=True, pais_antigos_preservados=True)
        (output / 'mundo.json').write_text(json.dumps(result, indent=2) + '\n')
    finally:
        lib.stop()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for opt in ('source', 'old-source', 'rom', 'old-rom', 'library', 'battery', 'hatched', 'output'):
        parser.add_argument('--' + opt, type=Path, required=True)
    args = parser.parse_args()
    make_legacy(args.old_source.resolve(), args.library.resolve(), args.old_rom.resolve(), args.battery, args.output.resolve())
    verify_world(args.source.resolve(), args.library.resolve(), args.rom.resolve(), args.hatched, args.output.resolve())
