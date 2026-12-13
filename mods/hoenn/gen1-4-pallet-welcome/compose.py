"""Test #212, #213 and the Pallet dialogue together on the two #210 inputs."""
import argparse
import json
from pathlib import Path
from build import HERE, apply, fix, sha


def changes(base, target):
    if len(base) != len(target):
        raise ValueError('Unexpected ROM size')
    for start in range(0, len(base), 4096):
        a, b = base[start:start+4096], target[start:start+4096]
        if a != b:
            for i, byte in enumerate(b):
                if byte != a[i]:
                    yield start+i, byte


def compose(base, edition):
    metadata = json.loads((HERE / 'validation.json').read_text())[edition]
    if sha(base) != metadata['parent']:
        raise ValueError(f'Expected {edition} from #210')
    used, report = {}, {}
    combined = bytearray(base)
    for layer in ('reaprendizado', 'fachadas', 'pallet-welcome'):
        folder = HERE.parent / ('gen1-4-' + layer)
        patch = (folder / (edition + '.bps')).read_bytes()
        if folder == HERE:
            expected, result = metadata['bps'], metadata['target']
        else:
            parent = json.loads((folder / 'manifest.json').read_text())[edition]
            expected, result = parent['bps_sha256'], parent['rom_sha256']
        target = apply(patch, base)
        if sha(patch) != expected or sha(target) != result:
            raise ValueError(f'Unexpected {layer} patch')
        diff = dict(changes(base, target))
        if not diff or used.keys() & diff.keys():
            raise ValueError(f'Empty or overlapping changes in {layer}')
        report[layer] = len(diff)
        used.update(diff)
        if folder != HERE:
            for offset, byte in diff.items():
                combined[offset] = byte
    # Reapply only the text edit over the other two layers and compare.
    candidate = fix(bytes(combined))
    if dict(changes(base, candidate)) != used:
        raise ValueError('The merged dialogue differs from its standalone edit')
    return candidate, dict(changes=report, target=sha(candidate))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    if args.base.resolve() == args.out.resolve():
        raise ValueError('Use a separate output folder')
    results = {}
    for ed in ('Normal', 'Hard'):
        name = f'Pokemon-Journey-Gen1-4-{ed}.gba'
        candidate, results[ed] = compose((args.base / name).read_bytes(), ed)
        dest = args.out / name
        if dest.exists() and sha(dest.read_bytes()) != results[ed]['target']:
            raise ValueError(f'Output already exists at {dest}')
        dest.write_bytes(candidate)
    (args.out / 'joint.json').write_text(json.dumps(results, indent=2) + '\n')


if __name__ == '__main__':
    main()
