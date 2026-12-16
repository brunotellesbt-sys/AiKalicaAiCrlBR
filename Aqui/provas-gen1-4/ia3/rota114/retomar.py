"""Cold-start every #253 battery on a newer pair, then repeat both sea trips with buttons."""
import ctypes
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from ligacao import ARCHIVE
from travessias import Campaign, Coast, FIELD, HERE, Voyage, badges, bridge, digest, members
from water_path_saves import slots


def replay(core, rom, case, label, seed, expected, out):
    out.mkdir(parents=True)
    with TemporaryDirectory() as tmp:
        file = Path(tmp) / 'old.sav'
        file.write_bytes(seed)
        try:
            game = Voyage(core, rom, file, Path(tmp), FIELD)
            game.table, game.coast = Campaign(rom).symbols(), Coast(rom.read_bytes())
            game.out, game.track, game.buttons, game.steps = out, [], [], []
            game.files, game.saves, game.atlas, game.blocked = {}, {}, {}, {}
            g, m, x, y, mode, index = expected['saves'][label]
            game.observe((g, m, x, y), mode)
            assert game.track[0][:6] == expected['track'][index][:6]
            assert badges(game) == expected['badges']
            before = members(core)
            if case == label == 'mar':
                game.sea()
                assert game.steps == [[d, j+1] for d, j in expected['steps']]
                assert [t[:6] for t in game.track[1:]] == [t[:6] for t in expected['track']]
                assert game.atlas == expected['atlas']
            else:
                game.resume(label, mode)
            assert badges(game) == expected['badges']
            previous = slots(seed)[1]
            for name in game.saves:
                backup, current = slots((out/(name+'.sav')).read_bytes())
                assert backup == previous
                previous = current
            return dict(seed=digest(seed), team=before, track=game.track, files=game.files,
                        inputs=game.buttons, saves=game.saves, steps=game.steps, atlas=game.atlas)
        finally:
            core.stop()


def main(library, roms, manifest, output, *intermediate):
    if not __debug__:
        raise RuntimeError('Execute sem -O')
    core = bridge(Path(library))
    core.read32.restype = ctypes.c_uint32
    chain = [Path(path).read_bytes() for path in (*intermediate, manifest)]
    archive = HERE/'provas.zip'
    assert digest(archive.read_bytes()) == ARCHIVE
    with ZipFile(archive) as z:
        for ed in ('Normal', 'Hard'):
            rom = Path(roms).resolve()/f'Pokemon-Journey-Gen1-4-{ed}.gba'
            sha = digest(rom.read_bytes())
            assert sha == json.loads(chain[-1])[ed]['rom_sha256']
            rows = {}
            for case in ('mar', 'sem', 'com'):
                prefix = f'{ed}/{case}/'
                old = json.loads(z.read(prefix+'percurso.json'))
                parent = old['rom']
                for data in chain:
                    layer = json.loads(data)[ed]
                    assert parent == layer['parent_sha256']
                    parent = layer['rom_sha256']
                assert parent == sha
                for label in old['saves']:
                    key = f'{case}/{label}'
                    seed = z.read(prefix + label + '.sav')
                    assert digest(seed) == old['files'][label+'.sav']
                    print(ed, key, flush=True)
                    rows[key] = replay(core, rom, case, label, seed, old, Path(output)/ed/key)
            result = dict(rom=sha, manifest=digest(chain[-1]), cases=rows)
            if intermediate:
                result["intermediate"] = [digest(data) for data in chain[:-1]]
            (Path(output)/ed/'resumo.json').write_text(json.dumps(result, indent=1)+'\n')


if __name__ == '__main__':
    main(*sys.argv[1:])
