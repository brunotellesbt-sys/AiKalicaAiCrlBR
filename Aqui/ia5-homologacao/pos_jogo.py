"""Replay the Galactic cells, qualifier plaza and first local S.S. Tidal voyage."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/hoenn'))
from validate_phione_daycare import DaycareRun
from validate_phione_frontier_trip import choose, task
from validate_atlas_final_source import constants


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def exercise(run, source, edition):
    proofs = ROOT / 'Aqui/provas-ia2-gen1-4'
    patches = ROOT / 'mods/hoenn'
    ed = edition.lower()
    used = {}

    def load(path):
        used[str(path.relative_to(ROOT))] = sha(path)
        run.cold(path)

    def at(name):
        return run.ns['location']() == run.ns['map_id'](name)

    def until(predicate, key=1, limit=180):
        for _ in range(limit):
            if predicate():
                return
            run.press(key)
        raise AssertionError(('Destination or field control did not return', run.ns['location'](), run.position()))

    def door(direction, destination):
        for _ in range(180):
            if at(destination):
                run.frames(120)
                return
            run.frames(1, direction)
        raise AssertionError(('Door', destination, run.position()))

    result = {'galactic': {}, 'plaza': {}, 'source_saves': used}
    samples = [
        ('before', proofs / 'galactic-final' / (ed + '-19-recrutas.sav'), 3),
        ('campaign', proofs / 'galactic-final' / (ed + '-galactic-concluida.sav'), 0),
        ('postgame', patches / 'gen1-4-postgame-repairs/provas' / (ed + '-galactic-concluida.sav'), 0),
    ]
    for case, battery, expected in samples:
        load(battery)
        assert at('JourneyGalacticHall')
        cells = [run.ns['native']('MapGridGetCollisionAt', x + 7, 6 + 7) for x in (6, 15, 24)]
        assert cells == [expected] * 3, (case, cells)
        result['galactic'][case] = cells
    # Walk around the control terminals and enter through the released tiles.
    for x, y in [(16, 11), (16, 6), (15, 6), (13, 6), (13, 7),
                 (7, 7), (7, 6), (6, 6), (7, 6), (7, 7), (13, 7),
                 (13, 6), (16, 6), (16, 7), (22, 7), (22, 6), (24, 6)]:
        run.go(x, y)
        if (x, y) in [(6, 6), (15, 6), (24, 6)]:
            run.picture(f'cela-{x}')
    run.cold(run.save('celas.sav'))
    assert at('JourneyGalacticHall') and run.position() == (24, 6)
    result['galactic']['continue'] = run.position()
    for case, file in [('won', 'cais-' + ed + '.sav'), ('five_badges', 'praca-cinco.sav')]:
        load(patches / 'gen1-4-qualifier-return/provas' / file)
        assert at('BattleFrontier_OutsideWest') and run.position()[1] == 67
        run.go(27, 67)
        run.go(25, 67)
        run.go(26, 67)
        assert run.unlocked()
        result['plaza'][case] = run.position()
    load(proofs / 'ligas-gen1-4' / (ed + '-pos-liga-com-bilhete.sav'))
    run.ns['warp']('LilycoveCity_Harbor', 8, 11)
    names, _ = constants(source, ['FLAG_MET_SCOTT_ON_SS_TIDAL', 'VAR_SS_TIDAL_STATE'])
    def met_scott():
        flag = names['FLAG_MET_SCOTT_ON_SS_TIDAL']
        return bool(run.read8(run.ns['save']() + run.ns['FLAG_OFFSET'] + flag // 8) & (1 << (flag % 8)))
    assert not met_scott()
    run.frames(3, 64)
    run.frames(20)
    run.press()
    until(lambda: task(run, 'Task_HandleMultichoiceInput'))
    run.frames(24)
    choices = run.symbols['sLilycoveSSTidalSelections']
    assert run.read8(choices) == 0 and run.read8(choices + 2) == 0xff
    run.press(64)  # The destination menu opens on Exit. Select Slateport.
    run.press()
    until(lambda: at('SSTidalCorridor'))
    until(lambda: met_scott() and run.unlocked())
    run.frames(90)
    until(run.unlocked)
    run.picture('scott-a-bordo')
    run.go(7, 10)
    door(64, 'SSTidalRooms')
    run.go(13, 12)
    run.go(14, 12)
    for _ in range(2):
        run.frames(3, 16)
        run.frames(18)
        run.press()
        run.frames(45)
        until(run.unlocked)
    assert run.ns['native']('VarGet', names['VAR_SS_TIDAL_STATE']) == 8  # SS_TIDAL_LAND_SLATEPORT
    run.go(13, 12)
    run.go(13, 15)
    door(128, 'SSTidalCorridor')
    run.go(1, 10)
    run.frames(3, 128)
    run.frames(18)
    run.press()
    until(lambda: at('SlateportCity_Harbor'))
    run.frames(150)
    assert run.position() == (8, 11) and met_scott()
    run.cold(run.save('slateport.sav'))
    assert at('SlateportCity_Harbor') and run.position() == (8, 11) and met_scott()
    run.picture('desembarque-continue')
    result['tidal'] = {'initial_placement': 'LilycoveCity_Harbor', 'met_scott': True,
                       'continue': ['SlateportCity_Harbor', *run.position()]}
    # Continue the same voyage through the regular Slateport attendant.
    run.frames(3, 64)
    run.frames(18)
    run.press()
    choose(run, 'MultichoiceList_SSTidalSlateportWithBF', 1)
    until(lambda: at('BattleFrontier_OutsideWest'))
    run.frames(180)
    assert run.position() == (19, 67)
    run.go(26, 67)
    door(64, 'BattleFrontier_ReceptionGate')
    until(run.unlocked)
    run.go(4, run.position()[1])
    run.go(4, 2)
    door(64, 'BattleFrontier_OutsideWest')
    run.go(25, run.position()[1])
    # Match Calls can interrupt this long path. Resume each step after the call.
    while run.position()[1] > 18:
        until(run.unlocked)
        y = run.position()[1]
        run.go(25, y - 1)
    run.go(19, 18)
    door(64, 'BattleFrontier_BattleDomeLobby')
    run.go(8, 15)
    run.frames(3, 64)
    run.frames(18)
    run.press()
    until(lambda: at('JourneyPWTLobby'))
    run.frames(150)
    assert run.position() == (11, 14)
    run.cold(run.save('pwt.sav'))
    assert at('JourneyPWTLobby') and run.position() == (11, 14)
    run.go(10, 14)
    assert run.unlocked()
    run.picture('pwt-continue')
    result['pwt'] = {'from': 'SlateportCity_Harbor', 'dock': [19, 67], 'continue': [11, 14],
                     'step': list(run.position())}
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('source', 'rom', 'library', 'output'):
        parser.add_argument('--' + key, type=Path, required=True)
    parser.add_argument('--edition', required=True, choices=['Normal', 'Hard'])
    args = parser.parse_args()
    run = DaycareRun(args.source, args.library, args.rom, args.output)
    try:
        result = exercise(run, args.source, args.edition)
        result.update(rom_sha256=sha(args.rom), elf_sha256=sha(args.source / 'pokeemerald.elf'))
        (args.output / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
    finally:
        run.lib.stop()
