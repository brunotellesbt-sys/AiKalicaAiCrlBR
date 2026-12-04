"""Build a playable Porygon edition from the repository ROM or its Phione/Frontier update."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'tools' / 'unova'))
from bps import apply

LAYERS = [
    ('atlas-route-pruning', '-atlas172-HJK'),
    ('pwt-complete-rosters', '-pwt-complete'),
    ('sootopolis-rescue', '-rescue'),
    ('titan-story', '-titans'),
    ('crossover-badges', '-crossover'),
    ('pwt-arena-positions', ''),
    ('phione-frontier', ''),
]


def install(source):
    digest = hashlib.sha256(source).hexdigest()
    editions = json.loads((HERE / 'validation.json').read_text())
    for edition, record in editions.items():
        if digest == record['repository_rom']:
            stem = f'Pokemon-Journey-Gen1-4-{edition}'
            for directory, suffix in LAYERS:
                patch = HERE.parent / directory / f'{stem}{suffix}.bps'
                source = apply(patch.read_bytes(), source)
        elif digest != record['phione_frontier']:
            continue
        if hashlib.sha256(source).hexdigest() != record['phione_frontier']:
            raise ValueError('The installed parent does not match the chapter manifest')
        patch = (HERE / f'{edition}.bps').read_bytes()
        if hashlib.sha256(patch).hexdigest() != record['patch_sha256']:
            raise ValueError('Unexpected chapter patch')
        result = apply(patch, source)
        if hashlib.sha256(result).hexdigest() != record['rom_sha256']:
            raise ValueError('Unexpected chapter ROM')
        return result
    raise ValueError('Expected the Gen 1–4 Normal or Hard repository ROM, or its Phione/Frontier update')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    if args.destination.exists():
        parser.error('Choose a new destination to preserve existing ROMs')
    result = install(args.source.read_bytes())
    with args.destination.open('xb') as handle:
        handle.write(result)
    print(hashlib.sha256(result).hexdigest(), args.destination)
