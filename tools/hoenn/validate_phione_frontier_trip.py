"""Replay the Dewford qualifying trip from an IA 2 battery on an integrated ROM."""
import argparse
import hashlib
import json
from pathlib import Path

from validate_atlas_final_source import constants
from validate_phione_daycare import DaycareRun


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def task(run, function):
    for index in range(16):
        address = run.symbols['gTasks'] + 40 * index
        if run.read8(address + 4) and run.read32(address) & ~1 == run.symbols[function]:
            return address
    return None


def choose(run, menu, index):
    for _ in range(100):
        address = task(run, 'Task_HandleMultichoiceInput')
        if address:
            menu_id = run.lib.read16(address + 8 + 2 * 7)
            items = run.read32(run.symbols['sMultichoiceLists'] + 8 * menu_id)
            assert items == run.symbols[menu], (menu, hex(items))
            break
        run.press()
    else:
        raise AssertionError(('Menu did not open', menu, run.position()))
    run.frames(18)
    # Several translation units define sMenu. Resolve the one used by the
    # active menu getter from its native Thumb literal load.
    getter = run.symbols['Menu_GetCursorPos']
    load = run.lib.read16(getter)
    assert load & 0xf800 == 0x4800
    cursor = run.read32(((getter + 4) & ~3) + (load & 255) * 4) + 2
    for _ in range(8):
        if run.read8(cursor) == index:
            break
        run.press(64 if run.read8(cursor) > index else 128)
    assert run.read8(cursor) == index
    run.press()


def trip(run, source, battery, badges, service):
    run.cold(battery)
    port = run.ns['map_id']('JourneyDewfordHarbor')
    island = run.ns['map_id']('BattleFrontier_OutsideWest')
    location = run.ns['location']
    if service != 'qualifier':
        # These two campaign saves resume on the island or in Slateport.
        # Place only the initial position at Dewford before using the captain.
        run.ns['warp']('JourneyDewfordHarbor', 11, 13)
    assert location() == port
    c, _ = constants(source, ['FLAG_BADGE01_GET', 'FLAG_KANTO_BADGE01_GET',
                               'FLAG_JOURNEY_QUALIFIER_WON', 'FLAG_SYS_GAME_CLEAR',
                               'FLAG_MET_SCOTT_ON_SS_TIDAL'])
    flags = run.ns['save']() + run.ns['FLAG_OFFSET']
    def flag(number):
        return bool(run.read8(flags + number // 8) & (1 << (number % 8)))
    extra = run.symbols['sExtraBadgeFlags']
    badge_flags = [c[region] + i for region in ('FLAG_BADGE01_GET', 'FLAG_KANTO_BADGE01_GET')
                   for i in range(8)] + [run.lib.read16(extra + 2*i) for i in range(8)]
    count = sum(map(flag, badge_flags))
    won = flag(c['FLAG_JOURNEY_QUALIFIER_WON'])
    champion = flag(c['FLAG_SYS_GAME_CLEAR'])
    scott = flag(c['FLAG_MET_SCOTT_ON_SS_TIDAL'])
    assert won == (service != 'qualifier')
    if service == 'qualifier':
        assert count == badges
    elif service == 'regular':
        assert champion and scott
    else:
        assert not champion and not scott
    run.go(11, 13)
    run.go(16, 13)
    run.frames(4, 64)
    run.frames(20)
    run.press()
    choose(run, 'sLavenderRegions', 1)
    choose(run, 'sLavenderHoennRegions0', 2)
    allowed = service == 'regular' or (not won and count >= 18)
    label = 'LavenderNetwork_FrontierText'
    if allowed:
        label = 'Journey_Ferry_BoardText' if won else 'LavenderNetwork_QualifierBoardText'
    string = run.symbols['gStringVar4']
    expected = bytes(run.read8(run.symbols[label] + i) for i in range(18))
    for _ in range(60):
        if bytes(run.read8(string + i) for i in range(len(expected))) == expected:
            break
        run.frames(4)
    else:
        raise AssertionError(('Missing boarding response', label))
    run.frames(35)
    run.picture('resposta')
    observations = 0
    for _ in range(750):
        if task(run, 'Task_Seagallop_1'):
            observations += 1
            if observations == 8:
                run.picture('travessia')
            run.frames(8)
        elif allowed and location() == island and run.unlocked():
            break
        elif not allowed and task(run, 'Task_HandleMultichoiceInput'):
            break
        else:
            run.press()
    else:
        raise AssertionError(('Ferry did not finish', location(), run.position()))
    result = dict(badges=count, response=label, voyage_observations=observations,
                  qualifier_won=won, champion=champion, met_scott=scott,
                  initial_placement=service != 'qualifier',
                  source_save_sha256=digest(battery), rom_sha256=digest(run.rom))
    if allowed:
        assert observations >= 8 and location() == island and run.position() == (20, 71)
        run.picture('chegada')
        saved = run.save('frontier.sav')
        run.cold(saved)
        assert location() == island and run.position() == (20, 71)
        run.picture('continue')
        result.update(continue_map='BattleFrontier_OutsideWest', continue_position=list(run.position()),
                      battery_sha256=digest(saved))
    else:
        assert observations == 0 and location() == port and run.position() == (16, 13)
        run.picture('retorno-menu')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('source', 'library', 'rom', 'battery', 'output'):
        parser.add_argument('--' + arg, type=Path, required=True)
    parser.add_argument('--service', choices=('qualifier', 'after-win', 'regular'), default='qualifier')
    parser.add_argument('--badges', type=int, choices=(17, 18, 20))
    args = parser.parse_args()
    run = DaycareRun(args.source, args.library, args.rom, args.output)
    try:
        result = trip(run, args.source, args.battery, args.badges, args.service)
        result['elf_sha256'] = digest(args.source / 'pokeemerald.elf')
        (args.output / 'trip.json').write_text(json.dumps(result, indent=2) + '\n')
    finally:
        run.lib.stop()
