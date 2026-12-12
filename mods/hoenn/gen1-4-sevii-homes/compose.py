"""Reproduce the separate #205 and #205 + #204 inputs to the Sevii fix."""
import argparse
import json
from pathlib import Path

from build import HERE, apply, bps, fix, sha


def variant(folder, edition, source):
    record = json.loads((folder / 'manifest.json').read_text())[edition]
    patch = (folder / (edition + '.bps')).read_bytes()
    if sha(source) != record['parent_sha256'] or sha(patch) != record.get('bps_sha256', record.get('patch_sha256')):
        raise ValueError(f'Invalid source or delta in {folder}')
    target = apply(patch, source)
    if sha(target) != record['rom_sha256']:
        raise ValueError(f'Invalid result for {folder}')
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', type=Path, required=True, help='Original #200 ROMs')
    parser.add_argument('--surf', type=Path, required=True, help='gen1-4-surf-v12 from #205')
    parser.add_argument('--rods', type=Path, required=True, help='gen1-4-varas from #204')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--candidate-roms', type=Path, help='Local directory for the combined candidates')
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    records = {}
    for ed in ('Normal', 'Hard'):
        name = f'Pokemon-Journey-Gen1-4-{ed}.gba'
        base = (args.base / name).read_bytes()
        surf = variant(args.surf, ed, base)
        area = variant(HERE.parent / 'gen1-4-area-paginas', ed, base)
        rods = variant(args.rods, ed, area)
        if not len(base) == len(surf) == len(area) == len(rods):
            raise ValueError('Unexpected size change')
        together = bytearray(surf)
        for i, (before, after) in enumerate(zip(area, rods)):
            if before != after:
                if surf[i] != before:
                    raise ValueError(f'Overlapping edits at {i:#x}')
                together[i] = after
        records[ed] = {}
        for key, src in (('surf', surf), ('both', bytes(together))):
            target = fix(src)
            delta = bps(src, target)
            if apply(delta, src) != target:
                raise ValueError('Invalid BPS')
            (args.out / f'{ed}-{key}.bps').write_bytes(delta)
            records[ed][key] = dict(parent=sha(src), target=sha(target), bps=sha(delta))
        if args.candidate_roms:
            args.candidate_roms.mkdir(exist_ok=True, parents=True)
            dest = args.candidate_roms / name
            if dest.resolve() == (args.base / name).resolve():
                raise ValueError('Keep the input ROMs separate')
            dest.write_bytes(fix(together))
    (args.out / 'surf.json').write_text(json.dumps(records, indent=2) + '\n')


if __name__ == '__main__':
    main()
