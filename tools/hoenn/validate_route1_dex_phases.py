"""Compare Route 1 on actual Kanto campaign batteries before Brock and after both Leagues."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil

from validate_dex_campaign_habitats import badge_state, walking_encounter
from validate_phione_daycare import DaycareRun, ROOT
from validate_phione_ecology_access import CAMPAIGN

SAVES = ROOT / 'Aqui/ia6-kanto/saves'
EARLY = ('normal-rota1.sav', CAMPAIGN['kanto-1'][-1])
LATE = ('normal-campeao-kanto-e-hoenn.sav', 'a4378e59f9298606dc8873c3111c53a0477d59315f1ea44c60949508019bcc42')


def settle(run):
    for _ in range(240):
        if run.unlocked():
            return
        run.press()
    raise AssertionError(('Field controls did not return', run.callback(), run.position()))


def leave_pallet(run):
    def in_map(name):
        return run.ns['location']() == run.ns['map_id'](name)

    assert in_map('PalletTown_PlayersHouse_2F_Frlg')
    run.picture('quarto')
    run.go(10, 6)
    run.go(10, 2)
    run.frames(20, 32)
    run.frames(250)
    settle(run)
    assert in_map('PalletTown_PlayersHouse_1F_Frlg')
    run.go(10, 7)
    run.go(4, 7)
    run.frames(45, 128)
    run.frames(330)
    settle(run)
    assert in_map('PalletTown_Frlg')
    run.picture('pallet')
    run.go(12, 8)
    run.go(12, 4)
    run.frames(45)
    settle(run)
    run.go(13, 4)
    run.go(13, 1)
    run.frames(54, 64)
    run.frames(110)
    assert in_map('Route1_Frlg')


def play(source, library, rom, output):
    digest = hashlib.sha256(rom.read_bytes()).hexdigest()
    rows = []
    for key, (filename, expected) in (('inicio', EARLY), ('pos-ligas', LATE)):
        folder = output / key
        run = DaycareRun(source, library, rom, folder)
        try:
            battery = SAVES / filename
            assert hashlib.sha256(battery.read_bytes()).hexdigest() == expected
            run.cold(battery)
            state = badge_state(run)
            run.select_fast_text()
            if key == 'inicio':
                assert state == dict(kanto=0, hoenn=0, total=0, fase=0)
                assert run.ns['location']() == run.ns['map_id']('Route1_Frlg')
                allowed, path = (21, 427), ((16, 48), (32, 48))
            else:
                assert state == dict(kanto=8, hoenn=8, total=24, fase=2)
                leave_pallet(run)
                allowed, path = (22, 428), ((64, 44), (128, 44))
            run.picture('rota')
            shore = run.save('rota1.sav')
            found = {}
            for attempt in range(1, 33):
                run.cold(shore)
                run.frames((attempt - 1) * 11)
                battle = walking_encounter(run, path, 'Route1_Frlg', allowed)
                number = battle['especie']
                if number not in found:
                    found[number] = dict(battle, tentativa=attempt)
                    shutil.copyfile(folder / 'encontro.png', folder / f'encontro-{number}.png')
                if set(found) == set(allowed):
                    break
            else:
                raise AssertionError(('Incomplete Route 1 field evidence', key, list(found)))
            result = dict(mapa_encontro='Route1_Frlg', especies_observadas=list(found.values()),
                          save_na_rota_sha256=hashlib.sha256(shore.read_bytes()).hexdigest())
            # Read the protagonist on a new Continue so this diagnostic cannot affect the encounter.
            run.cold(battery)
            result['heroi_gravado'] = run.ns['native']('VarGet', 0x405f)
            result['heroi_nativo'] = run.ns['native']('JourneyStoryPlayerHero')
            rows.append(dict(result, ponto=key, insignias=state, save=filename, save_sha256=expected))
        finally:
            run.lib.stop()
    (output / 'rota1.json').write_text(json.dumps(dict(rom_sha256=digest, texto='FAST', encontros=rows), indent=2) + '\n')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ('source', 'library', 'rom', 'output'):
        cli.add_argument('--' + key, type=Path, required=True)
    args = cli.parse_args()
    play(args.source.resolve(), args.library.resolve(), args.rom.resolve(), args.output.resolve())
