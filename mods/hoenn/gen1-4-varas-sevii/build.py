"""Rebuild the combined fishing and Sevii patch for the v12 distribution."""

import argparse
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PACKS = HERE.parent
ROOT = PACKS.parents[1]
sys.path.insert(0, str(ROOT / 'tools/hoenn'))
from build_gen1_4_good_rod import apply, bps, sha
from verify_gen1_4_atlas_campaign import changed_bytes


def read(directory, edition):
    return json.loads((directory / 'manifest.json').read_bytes())[edition]


def build(edition, games, output):
    name = f'Pokemon-Journey-Gen1-4-{edition}.gba'
    parent = (games / name).read_bytes()
    delta = (PACKS / 'gen1-4-surf-v12' / f'{edition}.bps').read_bytes()
    surf = read(PACKS / 'gen1-4-surf-v12', edition)
    assert sha(parent) == surf['parent_sha256'] and sha(delta) == surf['patch_sha256']
    v12 = apply(delta, parent)
    assert sha(v12) == surf['rom_sha256']
    pages = run_path(str(PACKS / 'gen1-4-surf-v12/build.py'))['paged'](parent, edition)
    events = PACKS / 'gen1-4-varas'
    original = read(events, edition)
    patch = (events / f'{edition}.bps').read_bytes()
    assert sha(pages) == original['parent_sha256'] and sha(patch) == original['bps_sha256']
    rods = apply(patch, pages)
    assert sha(rods) == original['rom_sha256']
    assert rods == run_path(str(events / 'build.py'))['transform'](pages, edition)
    edits = changed_bytes(pages, rods)
    assert len(edits) == 212 and not edits.keys() & changed_bytes(pages, v12).keys()
    merged = bytearray(v12)
    for offset, value in edits.items():
        merged[offset] = value
    merged = bytes(merged)
    assert changed_bytes(v12, merged) == edits

    houses = PACKS / 'gen1-4-sevii-homes'
    reference = json.loads((houses / 'surf.json').read_bytes())[edition]['both']
    delta = (houses / f'{edition}-both.bps').read_bytes()
    assert sha(merged) == reference['parent'] and sha(delta) == reference['bps']
    final = apply(delta, merged)
    assert final == run_path(str(houses / 'build.py'))['fix'](merged)
    assert sha(final) == reference['target']
    assert len(changed_bytes(merged, final)) == 14 and len(changed_bytes(v12, final)) == 226
    patch = bps(v12, final)
    assert apply(patch, v12) == final
    (output / name).write_bytes(final)
    (output / f'{edition}.bps').write_bytes(patch)
    return dict(parent_sha256=sha(v12), bps_sha256=sha(patch), rom_sha256=sha(final))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('games', type=Path, help='directory of the two #200 cartridges')
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    assert args.out.resolve() not in (args.games.resolve(), HERE)
    args.out.mkdir(exist_ok=True, parents=True)
    report = {e: build(e, args.games, args.out) for e in ('Normal', 'Hard')}
    (args.out / 'manifest.json').write_text(json.dumps(report, indent=2) + '\n')
