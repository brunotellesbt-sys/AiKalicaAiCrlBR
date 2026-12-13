"""Extract only the level-up slots and PP needed to verify the preserved mGBA runs."""
import argparse
import gzip
import json
from pathlib import Path
from zipfile import ZipFile

from partidas import digest, initial, party, pp

HERE = Path(__file__).resolve().parent


def reference(folder):
    table = {}
    for ed in ('Normal', 'Hard'):
        rom = (folder / f'Pokemon-Journey-Gen1-4-{ed}.gba').read_bytes()
        file = HERE.parents[2] / 'mods/hoenn/gen1-4-escadas-ligas/manifest.json'
        assert digest(rom) == json.loads(file.read_bytes())[ed]['rom_sha256']
        with ZipFile(HERE / (ed + '.zip')) as z:
            members = []
            for side in ('base', 'patch'):
                runs = json.loads(gzip.decompress(z.read(side + '.json.gz')))
                for _, _, data in runs['cases']:
                    members.extend(party(bytes.fromhex(data)))
            for path in z.namelist():
                if path.endswith('/resultado.json'):
                    members.extend(party(bytes.fromhex(json.loads(z.read(path))['party_bytes'])))
        for sid, level, moves, _, _ in members:
            key = f'{sid}/{level}'
            learned = initial(rom, sid, level)
            assert table.setdefault(key, learned) == learned
            for move in moves:
                assert table.setdefault(str(move), pp(rom, move)) == pp(rom, move)
    return table


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Execute sem -O.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base221', type=Path)
    print(json.dumps(reference(parser.parse_args().base221), sort_keys=True, separators=(',', ':')))
