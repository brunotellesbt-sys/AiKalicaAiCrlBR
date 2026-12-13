"""Obtain actual pre-extension saves on the distributed #210 builds."""
import ctypes
import json
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(HERE.parent/'pilotos'), str(ROOT/'tools/hoenn')]
from percorrer import AVATAR, FIELD, Run, digest, grid_word, image, prepare

SEA = (90, 0)
MOON = (96, 6)


def bridge(path):
    core = ctypes.CDLL(str(path.resolve()))
    core.image.restype = ctypes.c_void_p
    return core


def record(campaign, library, ed, folder):
    manifest = ROOT/'mods/hoenn/gen1-4-varas-sevii/manifest.json'
    expected = json.loads(manifest.read_bytes())[ed]['rom_sha256']
    assert digest(campaign) == expected
    folder.mkdir(parents=True, exist_ok=True)
    core = bridge(library)
    rows = []
    for x in range(1, 7):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            seed = tmp/'start.sav'
            start = ('JourneyRoute12Shipyard', 1, 0) if x == 3 else ('JourneyAtlasSea000', x, 0)
            seed.write_bytes(prepare(ed, 'surf', *start))
            game = Run(core, campaign, seed, tmp, FIELD)
            try:
                if x == 3:
                    image(core).save(folder/'porto.png')
                    game.walk('up', 14)
                    core.frames(50, 0)
                saved = folder/f'v12-{x}.sav'
                for n in range(2):
                    assert game.var(0x40dc) == 12 and game.unlocked()
                    assert game.location() == SEA and game.position() == (x, 0)
                    assert core.read8(AVATAR) & 8
                    if not n:
                        game.save_continue(saved)
                word = grid_word(core, x, -1)
                game.press(64, 28, 40)
                assert game.location() == SEA and game.position() == (x, 0) and game.unlocked()
                if x == 3:
                    image(core).save(folder/'antes.png')
                rows.append(dict(x=x, start=start, word=word, seed=digest(seed), battery=digest(saved)))
                print(ed, x, hex(word), flush=True)
            finally:
                core.stop()
    result = dict(edition=ed, rom=expected, cases=rows)
    (folder/'campanha.json').write_text(json.dumps(result, indent=2)+'\n')


if __name__ == '__main__':
    game, library, ed, out = sys.argv[1:]
    record(Path(game), Path(library), ed, Path(out))
