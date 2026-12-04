"""Exercise new games, original campaign saves and recovered batteries in mGBA."""
import argparse
import hashlib
import json
from pathlib import Path

from recover_ia6_avatar_saves import CAMPAIGN, MILESTONES, REFERENCE
from validate_atlas_final_source import constants
from validate_phione_daycare import DaycareRun, ROOT


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate(source, library, rom, openings, output, *, parent=False):
    run = DaycareRun(source, library, rom, output)
    native = run.ns['native']
    fields = ['__builtin_offsetof(struct SaveBlock1,vars)', '__builtin_offsetof(struct SaveBlock2,playerGender)',
              'sizeof(struct SaveBlock2)', '__builtin_offsetof(struct SaveBlock2,playerTrainerId)',
              '__builtin_offsetof(struct SaveBlock2,localTimeOffset)']
    if not parent:
        fields.append('__builtin_offsetof(struct SaveBlock2,journeyAvatar)')
    values, _ = constants(source, fields)
    assert [values[field] for field in fields] == ([8600, 16, 3892, 19, 160] if parent else
                                                    [8600, 16, 3892, 19, 160, 152])

    def identity():
        return dict(hero=native('JourneyStoryPlayerHero'), kanto=native('JourneyAvatarIsKanto'),
                    roles=[native('JourneyStoryRivalHero', i) for i in range(3)])

    def check(hero):
        current = identity()
        assert current['hero'] == hero and current['kanto'] == (hero <= 2), current
        assert sorted([hero, *current['roles']]) == [1, 2, 3, 4], current
        return current

    cases = {}
    try:
        story_vars = ['VAR_SOOTOPOLIS_CITY_STATE', 'VAR_MOSSDEEP_SPACE_CENTER_STATE', 'VAR_SKY_PILLAR_STATE']
        ids, _ = constants(source, story_vars)
        def story_state():
            return {name: native('VarGet', ids[name]) for name in story_vars}

        run.cold(CAMPAIGN / 'saves' / REFERENCE)
        before = check(1)
        start_state = story_state()
        assert list(start_state.values()) == [0, 0, 0]
        for name, value in zip(story_vars, (6, 3, 2)):
            native('VarSet', ids[name], value)
        assert list(story_state().values()) == [6, 3, 2] and check(1) == before
        run.cold(CAMPAIGN / 'saves' / MILESTONES[0])
        ship = story_state()
        assert list(ship.values()) == [6, 0, 2] and native('VarGet', 0x405f) == 3
        run.cold(CAMPAIGN / 'saves' / REFERENCE)
        native('VarSet', ids[story_vars[0]], 6)
        native('VarSet', ids[story_vars[2]], 2)
        native('VarSet', 0x405f, 3)
        assert story_state() == ship
        cases['rescue_setup'] = dict(addresses=ids, initial=start_state, ship=ship,
                                    named_setup_hero=before['hero'], observed_legacy_value=3)
        after = check(3 if parent else 1)
        cases['legacy_overwrite'] = dict(before=before, after=after)
        if not parent:
            # The corrupted legacy value reaches flash. Continue must restore it.
            run.cold(run.save('legacy-overwrite.sav'))
            assert native('VarGet', 0x405f) == 1
            cases['legacy_overwrite']['after_continue'] = check(1)

            for hero in range(1, 5):
                directory = openings / f'abertura-{hero-1}'
                opening = json.loads((directory / 'sevii-opening.json').read_bytes())
                assert opening['rom_sha256'] == sha(rom) and opening['controller_only']
                run.cold(directory / 'inicio.sav')
                original = check(hero)
                # Change the old variable and try the opening special again.
                different = hero % 4 + 1
                native('VarSet', 0x405f, different)
                assert check(hero) == original
                native('VarSet', 0x800d, different - 1)  # VAR_RESULT, consumed by the special
                native('JourneyBirthChooseAvatar')
                assert native('VarGet', 0x405f) == hero
                native('VarSet', 0x405f, different)
                run.cold(run.save(f'hero-{hero}.sav'))
                assert native('VarGet', 0x405f) == hero and check(hero) == original
                cases[opening['protagonist']] = dict(birth=opening['starting_region'], **original)

        for name in MILESTONES:
            old = CAMPAIGN / 'saves' / name
            run.cold(old)
            assert check(3)['hero'] == 3
            badges = native('JourneyTotalBadgeCount')
            location = run.ns['location']()
            starter = run.party()[0]
            assert starter[-1] == 0x7169b04c
            record = dict(original=sha(old), original_hero=3, badges=badges, map=location, starter_pid=starter[-1])
            new = ROOT / 'Aqui/ia5-protagonista/saves' / name
            run.cold(new)
            assert run.party()[0] == starter
            assert run.ns['location']() == location and native('JourneyTotalBadgeCount') == badges
            assert native('VarGet', 0x405f) == 1
            record.update(repaired=sha(new), **check(1))
            cases[name] = record
        (output / 'result.json').write_text(json.dumps(dict(rom=sha(rom), parent=parent, cases=cases), indent=2) + '\n')
    finally:
        run.lib.stop()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('source', 'library', 'rom', 'openings', 'output'):
        parser.add_argument('--' + key, required=True, type=Path)
    parser.add_argument('--parent', action='store_true')
    opts = parser.parse_args()
    validate(opts.source.resolve(), opts.library.resolve(), opts.rom.resolve(), opts.openings.resolve(),
             opts.output.resolve(), parent=opts.parent)
