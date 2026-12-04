"""Rebuild the two Gen 1–4 ROMs and check their evidence and repaired batteries."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

from recover_ia6_avatar_saves import MILESTONES, ROOT, recover
from verify_frontier_dex_habitats import FRONTIER, PACK as PREVIOUS, apply, rebuild

PACK = ROOT / 'mods/hoenn/persistent-avatar'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verify(output=None):
    manifest = json.loads((PACK / 'validation.json').read_bytes())
    previous = json.loads((PREVIOUS / 'validation.json').read_bytes())
    frontier = json.loads((FRONTIER / 'validation.json').read_bytes())
    batteries = dict(recover())
    for name, data in batteries.items():
        assert data == (ROOT / 'Aqui/ia5-protagonista/saves' / name).read_bytes(), name
    assert set(manifest['editions']) == {'Normal', 'Hard'}
    for edition, row in manifest['editions'].items():
        parent = rebuild(edition, previous, frontier)
        assert digest(parent) == row['parent_sha256']
        patch = (PACK / f'{edition}.bps').read_bytes()
        assert digest(patch) == row['patch_sha256']
        rom = apply(patch, parent)
        assert len(rom) == len(parent) and digest(rom) == row['rom_sha256']
        archive = PACK / f'{edition}.zip'
        assert digest(archive.read_bytes()) == row['proof_sha256']
        with ZipFile(archive) as bundle:
            old = json.loads(bundle.read('parent/result.json'))
            new = json.loads(bundle.read('corrigida/result.json'))
            assert old['rom'] == row['parent_sha256'] and new['rom'] == row['rom_sha256']
            assert old['cases']['legacy_overwrite']['after']['hero'] == 3
            public = json.loads(bundle.read('publico/result.json'))
            assert public['rom'] == frontier['editions'][edition]['rom_sha256']
            cases = new['cases']
            check = cases['legacy_overwrite']
            assert check['before'] == check['after'] == check['after_continue']
            assert check['after']['hero'] == 1
            for hero, name in enumerate(('Red', 'Leaf', 'Brendan', 'May'), start=1):
                choice = json.loads(bundle.read(f'abertura-{hero-1}/sevii-opening.json'))
                assert choice['controller_only'] and choice['rom_sha256'] == new['rom'] and choice['protagonist'] == name
                assert cases[name]['hero'] == hero and sorted([hero, *cases[name]['roles']]) == [1, 2, 3, 4]
            for name in MILESTONES:
                for report in (cases, old['cases'], public['cases']):
                    assert report[name]['repaired'] == digest(batteries[name]) and report[name]['hero'] == 1
            chrome = json.loads(bundle.read('chromium.json'))
            assert chrome['sha'] == new['rom'] and chrome['frames'] > 360 and chrome['estado'] > 1000
        if output is not None:
            output.mkdir(parents=True, exist_ok=True)
            path = output / f'Pokemon-Journey-Gen1-4-{edition}.gba'
            if path.exists():
                if path.read_bytes() != rom:
                    raise FileExistsError(path)
            else:
                with path.open('xb') as stream:
                    stream.write(rom)
        print(edition, row['rom_sha256'], flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    verify(parser.parse_args().output)
