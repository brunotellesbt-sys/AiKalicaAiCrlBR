"""Test old batteries against a candidate. Exit 1 even if only one landing is invalid."""
import argparse
import ctypes
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from percursos import AVATAR, FIELD, ROOT, Run, bridge, grid_word, image
from water_path_saves import (ARCHIVE_HASH, CASES, EDITIONS, FLAGS, PAYLOAD, PROOFS,
                              WATER, check_avatar, digest, slots)

# Valid beach and sea tiles of v13. Review explicitly if the exterior changes here.
TILES = {(15, 7): 0x3011, (15, 9): 0x4011, (18, 18): 0x3134, (18, 20): 0x4011,
         (17, 8): 0x112b, (20, 19): 0x112b}


def observe(game, folder, name):
    x, y = game.position()
    core = game.c
    frame = folder / f'{name}.png'
    image(core).save(frame)
    return dict(xy=[x, y], map=list(game.location()), unlocked=game.unlocked(),
                word=grid_word(core, x, y), mode=core.read8(AVATAR) & 31,
                height=core.read8(0x0200159b) & 15, geometry=game.var(0x40dc),
                frame=digest(frame.read_bytes()))


def validate(state, xy, tiles):
    expected = 8 if xy in WATER else 1
    assert state['map'] == [37, 56] and state['xy'] == list(xy), 'posição'
    assert state['unlocked'], 'controle'
    assert state['word'] == tiles[xy] and state['height'] == tiles[xy] >> 12, 'piso'
    assert state['mode'] == expected, 'a pé no mar' if expected == 8 else 'Surf em terra'


def replay(core, rom, data, xy, dest, tiles):
    dest.mkdir(parents=True)
    result = dict(source=digest(data), expected_xy=xy, expected_mode=8 if xy in WATER else 1)
    with TemporaryDirectory() as tmp:
        seed = Path(tmp) / 'original.sav'
        seed.write_bytes(data)
        prior = slots(data)[1]
        try:
            game = Run(core, rom, seed, seed.parent, FIELD)
            first = result['first'] = observe(game, dest, 'primeiro')
            validate(first, xy, tiles)
            saved = dest / 'novo.sav'
            result['save'] = game.save_continue(saved)
            after = result['after'] = observe(game, dest, 'segundo')
            validate(after, xy, tiles)
            assert first['geometry'] == after['geometry'], 'versão de geometria instável'
            backup, current = slots(saved.read_bytes())
            assert prior == backup, 'perda da cópia anterior'
            block = current[1][PAYLOAD:]
            assert block[FLAGS] == prior[1][PAYLOAD:][FLAGS], 'mudança de flags'
            check_avatar(block, xy, after['mode'], after['height'])
        except (AssertionError, StopIteration, ValueError) as error:
            result['failure'] = str(error) or type(error).__name__
        finally:
            core.stop()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('library', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--roms', type=Path, default=ROOT/'roms')
    parser.add_argument('--margem-248', action='store_true',
                        help='Exige o corredor seco de altura 3 nas duas casas inferiores.')
    args = parser.parse_args()
    tiles = TILES.copy()
    if args.margem_248:
        # The height transition now sits one column inland, not on the shore.
        tiles.update({(15, 9): 0x3011, (18, 20): 0x3011})
    core = bridge(args.library)
    core.read32.restype = ctypes.c_uint32
    assert digest(PROOFS.read_bytes()) == ARCHIVE_HASH
    report = dict(archive=ARCHIVE_HASH, editions={})
    args.output.mkdir(parents=True)
    if args.margem_248:
        report['shore'] = 248
    failures = 0
    with ZipFile(PROOFS) as z:
        for edition in EDITIONS:
            rom = (args.roms/f'Pokemon-Journey-Gen1-4-{edition}.gba').resolve()
            rows = {}
            identity = digest(rom.read_bytes())
            report['editions'][edition] = dict(rom=identity, cases=rows)
            for name, (origin, point, _) in CASES.items():
                for label, xy in (('continue', point), ('retorno', origin)):
                    key = f'{name}/{label}'
                    raw = z.read(f'{edition}/{key}.sav')
                    row = replay(core, rom, raw, xy, args.output/edition/key, tiles)
                    rows[key] = row
                    failures += int('failure' in row)
                    print(edition, key, row.get('failure', 'OK'), flush=True)
            assert digest(rom.read_bytes()) == identity
    report['failures'] = failures
    (args.output/'resumo.json').write_text(json.dumps(report, indent=2, ensure_ascii=False)+'\n')
    print(f'{failures} de {len(CASES)*len(EDITIONS)*2} retomadas reprovadas.')
    return int(failures != 0)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Execute sem -O.')
    raise SystemExit(main())
