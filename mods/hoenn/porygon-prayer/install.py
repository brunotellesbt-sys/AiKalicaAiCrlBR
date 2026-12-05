"""Install the Porygon chapter for the original or integrated Gen 1–4 campaign."""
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


def digest(data):
    return hashlib.sha256(data).hexdigest()


def checked_patch(source, directory, edition, record):
    patch = (directory / f'{edition}.bps').read_bytes()
    if digest(patch) != record['patch_sha256']:
        raise ValueError(f'Unexpected patch in {directory.name}')
    result = apply(patch, source)
    if digest(result) != record['rom_sha256']:
        raise ValueError(f'Unexpected {edition} ROM after {directory.name}')
    return result


def install(source, integrated=False):
    current = digest(source)
    editions = json.loads((HERE / 'validation.json').read_text())
    for edition, record in editions.items():
        if current == record['repository_rom']:
            stem = f'Pokemon-Journey-Gen1-4-{edition}'
            for directory, suffix in LAYERS:
                patch = HERE.parent / directory / f'{stem}{suffix}.bps'
                source = apply(patch.read_bytes(), source)
            current = digest(source)
            if current != record['phione_frontier']:
                raise ValueError('The installed parent does not match the chapter manifest')
            break

    if integrated:
        for name in ('frontier-dex-habitats', 'persistent-avatar', 'avatar-coast-campaign', 'porygon-campaign'):
            directory = HERE.parent / name
            candidates = json.loads((directory / 'validation.json').read_bytes())['editions']
            for edition, record in candidates.items():
                if current == record['parent_sha256']:
                    source = checked_patch(source, directory, edition, record)
                    current = record['rom_sha256']
                    break
        if current in {r['rom_sha256'] for r in candidates.values()}:
            return source
        raise ValueError('Expected a Gen 1–4 ROM from the integrated campaign chain')

    for edition, record in editions.items():
        if current == record['phione_frontier']:
            return checked_patch(source, HERE, edition, record)
    raise ValueError('Expected the Gen 1–4 Normal or Hard repository ROM, or its Phione/Frontier update')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    parser.add_argument('--integrada', action='store_true', help='incluir o protagonista, a costa e o pós-jogo')
    args = parser.parse_args()
    if args.destination.exists():
        parser.error('Choose a new destination to preserve existing ROMs')
    result = install(args.source.read_bytes(), integrated=args.integrada)
    with args.destination.open('xb') as handle:
        handle.write(result)
    print(hashlib.sha256(result).hexdigest(), args.destination)
