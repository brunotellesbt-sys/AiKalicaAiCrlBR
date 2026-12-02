"""Reach wild encounters by walking from authenticated Gen 1–4 campaign batteries."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

from validate_phione_daycare import DaycareRun, ROOT
from validate_phione_ecology_access import fish_in_celadon

KANTO = 'Aqui/ia6-kanto/saves/'
CASES = {
    'celadon-pos-erika': (KANTO + 'normal-insignia-de-erika.sav',
                         '20f41dca2d1461569b538f6c07a39909e6d17906aaee96082ca38b9e9d2aac7d',
                         'CeladonCity_Gym_Frlg', 'CeladonCity_Frlg', 3, (283,), (), ()),
    'entrada-mt-moon': (KANTO + 'normal-rota4-apos-eren.sav',
                        '923097e4c7c6899e48dbed30733d9c70b6d903706ba145b5f3946102a4f67181',
                        'Route4_Frlg', 'MtMoon_1F_Frlg', 1, (231, 343),
                        ((16, 115), (64, 60)), ((64, 80), (128, 45), (64, 50), (128, 70))),
    'fossil-mt-moon': (KANTO + 'normal-mt-moon-fossil.sav',
                       '585100efb63f356adaec347d55ba515015705e1e21b8722b7cad87917478da31',
                       'MtMoon_B2F_Frlg', 'MtMoon_B2F_Frlg', 1, (231, 343),
                       ((64, 55),), ((16, 81), (32, 81))),
    'fiery-path': ('Aqui/provas-ia2-gen1-4/campanha-sete/FieryPath-Eren2-5.sav',
                   'b99d7c0ef5f53656993f9c17b5ac66f58c73ad9128032860fc46712b43ead5cd',
                   'FieryPath', 'FieryPath', 5, (246,), (), ((64, 88), (128, 78))),
}


def badge_state(run):
    native = run.ns['native']
    return dict(kanto=native('JourneyGymBadgeCount', 1), hoenn=native('JourneyGymBadgeCount', 0),
                total=native('JourneyTotalBadgeCount'), fase=native('JourneyWildPhase'))


def walking_encounter(run, walk, destination, allowed):
    for i in range(1500):
        if run.callback() == 'BattleMainCB2':
            break
        if run.unlocked():
            key, frames = walk[i % len(walk)]
            run.frames(frames, key)
            run.frames(7)
        else:
            run.press()
    assert run.callback() == 'BattleMainCB2' and run.ns['location']() == run.ns['map_id'](destination)
    run.frames(230)
    flags = run.read32(run.symbols['gBattleTypeFlags'])
    species = run.mon(run.symbols['gParties'] + 6 * run.mon_size)[0]
    assert not flags & (1 << 3) and species in allowed, (flags, species)
    census = json.loads(gzip.decompress((ROOT / 'mods/hoenn/phione-egg/ecologia/censo-local.json.gz').read_bytes()))
    pool, = [row['species']['493'] for row in census['map_areas']
             if row['map'] == destination and row['field'] == 'land_mons']
    assert species in pool
    run.picture('encontro')
    return dict(mapa_encontro=destination, especie=species, posicao_encontro=run.position(),
                especies_censo=pool, flags_batalha=flags)


def inspect(source, library, rom, output, case):
    relative, expected, start, destination, count, allowed, route, walk = CASES[case]
    battery = ROOT / relative
    assert hashlib.sha256(battery.read_bytes()).hexdigest() == expected
    run = DaycareRun(source, library, rom, output)
    try:
        run.cold(battery)
        assert run.ns['location']() == run.ns['map_id'](start)
        state = badge_state(run)
        assert state['total'] == count and state['fase'] == 0
        run.select_fast_text()
        origin = run.position()
        run.picture('partida')
        if case == 'celadon-pos-erika':
            run.go(6, 17)
            run.frames(40, 128)
            run.frames(50)
            run.frames(20, 128)
            run.frames(300)
            assert run.position() == (11, 31) and run.ns['location']() == run.ns['map_id'](destination)
            # Walk around the buildings to the public south bank of the pond.
            for point in ((11, 34), (19, 34), (19, 35), (23, 35), (23, 36),
                          (40, 36), (40, 33), (25, 33), (25, 24)):
                run.go(*point)
            run.frames(3, 64)
            run.frames(33)
            assert run.ns['native']('IsPlayerFacingSurfableFishableWater')
            run.save('margem-sem-preparo.sav')
        for key, frames in route:
            run.frames(frames, key)
            run.frames(100)
        assert run.ns['location']() == run.ns['map_id'](destination)
        for _ in range(200):
            if run.unlocked() or run.callback() == 'BattleMainCB2':
                break
            run.press()
        else:
            raise AssertionError(('No field control after reaching', destination))
        run.picture('acesso')
        if case == 'celadon-pos-erika':
            result = fish_in_celadon(run, source, from_campaign=True)
            result.update(vara_preparada_na_margem=True, mapa_encontro=destination)
        else:
            result = walking_encounter(run, walk, destination, allowed)
        result.update(caso=case, save=relative, save_sha256=expected, mapa_partida=start,
                      posicao_partida=origin, insignias=state, texto='FAST', encontro_forcado=False,
                      rom_sha256=hashlib.sha256(rom.read_bytes()).hexdigest())
        (output / 'percurso.json').write_text(json.dumps(result, indent=2) + '\n')
    finally:
        run.lib.stop()


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ('source', 'library', 'rom', 'output'):
        cli.add_argument('--' + key, type=Path, required=True)
    cli.add_argument('--case', choices=CASES, required=True)
    args = cli.parse_args()
    inspect(args.source.resolve(), args.library.resolve(), args.rom.resolve(), args.output.resolve(), args.case)
