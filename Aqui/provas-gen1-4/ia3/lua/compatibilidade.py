"""Check a second public Continue and SAVE on #215 before migrating to the private beach."""
from hashlib import sha256
import json
import struct
from pathlib import Path
import sys
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile

from campanha import AVATAR, FIELD, HERE, SEA, bridge
from percorrer import Run, Source, digest, grid_word, profile, symbols
from percurso import CHANNEL, ISLAND, observe

PUBLIC = {
    'Normal': 'c12ace17eaf5450be306e3e3819e46dbc5ba1e6ea9e671435b654d1b683f3e77',
    'Hard': '80b6999de498499cd9950684e2e3262f68099e03749dd33f0265f4db1767ca21',
}


def compare(source, games, headers, library, out):
    core = bridge(library)
    table, view = symbols(source), Source(source)
    with ZipFile(HERE/'provas.zip') as archive, ZipFile(out, 'x', compression=ZIP_DEFLATED) as output:
        for ed, expected in PUBLIC.items():
            campaign = games/f'Pokemon-Journey-Gen1-4-{ed}.gba'
            assert digest(campaign) == expected
            proof = json.loads(archive.read(ed+'/percurso.json'))
            assert digest(source/'pokeemerald.elf') == proof['elf']
            cases = []
            with tempfile.TemporaryDirectory() as td:
                tmp = Path(td)
                profile(source, headers/(ed+'.gba'), ed, table, tmp)
                rom = tmp/'pokeemerald.gba'
                assert digest(rom) == proof['rom']
                for x in range(1, 7):
                    seed = tmp/'origem.sav'
                    seed.write_bytes(archive.read(f'{ed}/v12-{x}.sav'))
                    assert digest(seed) == proof['files'][f'v12-{x}.sav']
                    saved, final = tmp/'campanha.sav', tmp/'praia.sav'
                    game = Run(core, campaign, seed, tmp, FIELD)
                    try:
                        game.press(64, 28, 40)
                        assert game.var(0x40dc) == 12 and game.unlocked()
                        assert game.location() == SEA and game.position() == (x, 0)
                        assert core.read8(AVATAR) & 31 == 8 and grid_word(core, x, -1) == 0x3ff
                        game.save_continue(saved)
                        assert game.location() == SEA and game.position() == (x, 0)
                    finally:
                        core.stop()
                    game = Run(core, rom, saved, tmp, table['CB2_Overworld'][0] | 1)
                    try:
                        old = observe(game, table, view, (CHANNEL, x, 0), True)
                        assert grid_word(core, x, -1) == 0x112b
                        game.walk('up', 1)
                        new = observe(game, table, view, (ISLAND, x+7, 55), True)
                        game.save_continue(final)
                        assert new == observe(game, table, view, (ISLAND, x+7, 55), True)
                        game.walk('down', 1)
                        assert old == observe(game, table, view, (CHANNEL, x, 0), True)
                    finally:
                        core.stop()
                    for path in (saved, final):
                        output.writestr(f'{ed}/{x}-{path.name}', path.read_bytes())
                    cases.append(dict(start=old, landing=new, public=digest(saved), private=digest(final)))
                    print(ed, x, flush=True)
            result = dict(parent=proof['parent'], public=expected, private=proof['rom'], elf=proof['elf'], cases=cases)
            output.writestr(f'{ed}.json', json.dumps(result, indent=2)+'\n')


def check(path):
    from test_lavender_save_migration import latest_save_block

    with ZipFile(HERE/'provas.zip') as archive, ZipFile(path) as output:
        assert len(output.namelist()) == 26
        for ed, campaign in PUBLIC.items():
            run = json.loads(archive.read(ed+'/percurso.json'))
            report = json.loads(output.read(ed+'.json'))
            assert report['public'] == campaign
            assert (report['parent'], report['private'], report['elf']) == (run['parent'], run['rom'], run['elf'])
            assert len(report['cases']) == 6
            for x, case in enumerate(report['cases'], 1):
                origin = latest_save_block(archive.read(f'{ed}/v12-{x}.sav'))
                assert case['start'] == [CHANNEL, x, 0, 0x112b]
                assert case['landing'] == [ISLAND, x+7, 55, 0x112b]
                for name, key, version, point in [('campanha', 'public', 12, (x, 0, 90, 0)),
                                                   ('praia', 'private', 13, (x+7, 55, 96, 6))]:
                    raw = output.read(f'{ed}/{x}-{name}.sav')
                    assert len(raw) == 131072 and sha256(raw).hexdigest() == case[key]
                    block = latest_save_block(raw)
                    assert struct.unpack_from('<hhBB', block) == point
                    assert struct.unpack_from('<H', block, 0x2198+2*0xdc)[0] == version
                    assert block[0x1e30:0x2198] == origin[0x1e30:0x2198]
            print(ed, '6 pares de saves conferidos')


if __name__ == '__main__':
    if len(sys.argv) == 1:
        archived = HERE/'compatibilidade.zip'
        assert digest(archived) == 'ff8748fa4e07de0f8d40d95017705634210c258c2cdb653f9b7ebabe598e5ead'
        check(archived)
    else:
        compare(*map(Path, sys.argv[1:]))
        check(Path(sys.argv[-1]))
