"""Play New Game on Six Island up to the first wild battle on Water Path."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil

from validate_dex_campaign_habitats import badge_state, walking_encounter
from validate_phione_daycare import DaycareRun


def play(source, library, rom, output):
    run = DaycareRun(source, library, rom, output)

    def action(key=1, held=1, released=45):
        run.frames(held, key)
        run.frames(released)

    def here(name):
        return run.ns['location']() == run.ns['map_id'](name)

    def choice():
        symbol = run.symbols['Task_HandleMultichoiceInput']
        return any(run.read8(task + 4) and run.read32(task) & ~1 == symbol
                   for task in range(run.symbols['gTasks'], run.symbols['gTasks'] + 640, 40))

    def advance():
        for index in range(320):
            action()
            if index >= 2 and run.unlocked():
                return
        raise AssertionError('Field controls remained locked')

    try:
        # Each instance has a fresh temporary ROM and flash backing.
        target = run.ns['emulator_rom']
        run.lib.stop()
        shutil.copyfile(rom, target)
        assert run.lib.start(str(target).encode())
        run.frames(700)
        region = avatar = island = False
        for i in range(700):
            if not region and choice():
                run.frames(45)
                run.picture('regiao')
                action(128)
                action(128)
                action()
                region = True
                continue
            if here('InsideOfTruck') and choice():
                run.frames(45)
                if not avatar:
                    action()
                    avatar = True
                    continue
                if not island:
                    for _ in range(5):
                        action(128)
                    run.picture('ilha')
                    action()
                    island = True
                    continue
            if run.callback() == 'CB2_NamingScreen':
                action()
                action(8)
                action()
            else:
                action(8 if i < 3 else 1)
            if island and here('InsideOfTruck') and run.unlocked():
                break
        assert region and island and run.read8(run.symbols['gJourneyIntroRegion']) == 2
        for _ in range(45):
            action(16, 8, 20)
            if not here('InsideOfTruck'):
                break
        for _ in range(200):
            action()
            if here('JourneyFamilyBedroom14') and run.unlocked():
                break
        assert here('JourneyFamilyBedroom14') and not run.party()
        run.select_fast_text()
        run.picture('quarto')
        run.cold(run.save('casa.sav'))
        action(16, 65)
        action(64, 65)
        action(32, 20)
        run.frames(260)
        advance()
        assert here('SixIsland_House_Frlg')
        run.go(10, 3)
        run.go(4, 3)
        action(128, 2)
        action()
        advance()
        for _ in range(200):
            if run.party() and run.unlocked():
                break
            action()
        assert len(run.party()) == 1 and run.party()[0][0] == 1
        run.picture('inicial')
        for pos in ((10, 3), (10, 7), (4, 7)):
            run.go(*pos)
        action(128, 45, 320)
        advance()
        assert here('SixIsland_Frlg')
        run.picture('cidade')
        run.cold(run.save('cidade.sav'))
        for pos in ((22, 18), (22, 13), (23, 13)):
            run.go(*pos)
        action(16, 17, 70)
        assert here('SixIsland_WaterPath_Frlg')
        run.picture('water-path')
        run.go(8, 53)
        run.go(8, 56)
        run.picture('grama')
        state = badge_state(run)
        assert state == dict(kanto=0, hoenn=0, total=0, fase=0)
        result = walking_encounter(run, ((128, 60), (64, 60)), 'SixIsland_WaterPath_Frlg', (206, 403))
        result.update(rom_sha256=hashlib.sha256(rom.read_bytes()).hexdigest(), jogo_novo=True,
                      inicial=1, insignias=state, texto='FAST', encontro_forcado=False)
        (output / 'percurso.json').write_text(json.dumps(result, indent=2) + '\n')
    finally:
        run.lib.stop()


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ('source', 'library', 'rom', 'output'):
        cli.add_argument('--' + key, type=Path, required=True)
    args = cli.parse_args()
    play(args.source.resolve(), args.library.resolve(), args.rom.resolve(), args.output.resolve())
