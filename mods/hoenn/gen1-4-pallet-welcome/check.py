"""Check both published-parent patches against private copies of the #210 games."""
import argparse
import json
from pathlib import Path
from build import HERE, LINES, apply, encode, fix, sha

# Original message boundaries, checked separately from the builder's terminator search.
RANGES = {0x33D8B8: 30, 0x33D8D6: 126, 0x35279F: 37, 0x3527C4: 41, 0x352AC7: 302}


def verify(base, edition, report):
    parent = (base / f'Pokemon-Journey-Gen1-4-{edition}.gba').read_bytes()
    patch = (HERE / (edition + '.bps')).read_bytes()
    assert sha(parent) == report['parent'] and sha(patch) == report['bps']
    target = apply(patch, parent)
    assert sha(target) == report['target'] and len(target) == len(parent)
    assert len(LINES) == len(RANGES) and {x[0] for x in LINES} == RANGES.keys()
    restored = bytearray(target)
    changed = 0
    for pos, caller, _, text in LINES:
        end = pos + RANGES[pos]
        assert target[pos:end] == encode(text).ljust(end - pos, b'\xff')
        assert parent[pos:end] != target[pos:end]
        changed += sum(a != b for a, b in zip(parent[pos:end], target[pos:end]))
        restored[pos:end] = parent[pos:end]
        assert target[caller:caller+4] == parent[caller:caller+4]
    assert restored == parent and fix(parent) == target
    for offset in (LINES[0][0], LINES[0][1]):
        broken = bytearray(parent)
        broken[offset] ^= 1
        try:
            fix(broken)
        except ValueError:
            continue
        raise AssertionError(f'Accepted altered input at {offset:#x}')
    print(edition, 'OK —', changed, 'bytes em cinco mensagens, dois casos negativos')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Execute sem a opção -O para validar os BPS.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', type=Path, required=True)
    args = parser.parse_args()
    metadata = json.loads((HERE / 'validation.json').read_text())
    for ed in ('Normal', 'Hard'):
        verify(args.base, ed, metadata[ed])
