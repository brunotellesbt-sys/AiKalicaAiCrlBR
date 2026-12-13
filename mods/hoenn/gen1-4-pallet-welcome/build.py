"""Adjust the Pallet welcome and lab introductions in both Gen 1–4 editions."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'tools/hoenn'))
from build_gen1_4_good_rod import address, apply, bps, sha

# Each entry identifies one existing message, its caller and its original digest.
# Keep the native name variables, the lab menu, rewards and story scripts intact.
LINES = (
    (0x33D8B8, 0x33D601, '7f498beb008083e3bf54feb2cd85cd7e38dceb4190dd56857023c042d66bad51',
     'OAK: Wait!\nOver here!'),
    (0x33D8D6, 0x33D642, '3e689f6c9b98e517dc6239e78c8cd6507acf49bdd25b87c4054143161491823e',
     'OAK: I study the POKéMON\nof KANTO.\fThere’s someone at my LAB\nI’d like you to meet.\fCome with me!'),
    (0x35279F, 0x351AFC, 'aea6891c6219b708630bfb541a69b884b5776c82db9afb832fa1ad7eedd71530',
     '@: PROF. OAK!\nWhat took so long?'),
    (0x352AC7, 0x351B08, '7b0a02bc59579a408f00635e33abd27f282b86caca393792402bc866e29a9e64',
     'OAK: Sorry, @!\nThanks for waiting.\f#, see those three\nPOKé BALLS?\f'
     'Each holds a different\nPOKéMON from KANTO.\fTalk to me when you’re ready\nto choose your partner.'),
    (0x3527C4, 0x351B1E, '690c673fb2152fd471564f7bebccbb305273d9e5e9ae61ae5b0d4b836853aca4',
     '@: Hey, PROF. OAK!\nWhat about me?'),
)


def encode(text):
    alphabet = {' ': 0, 'é': 0x1b, '!': 0xab, '?': 0xac, '.': 0xad, '’': 0xb4,
                ',': 0xb8, ':': 0xf0, '\n': 0xfe, '\f': 0xfb}
    for chars, first in [('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 0xbb), ('abcdefghijklmnopqrstuvwxyz', 0xd5)]:
        alphabet.update({ch: first + i for i, ch in enumerate(chars)})
    names = {'@': b'\xfd\x06', '#': b'\xfd\x01'}
    return b''.join(names[c] if c in names else bytes([alphabet[c]]) for c in text) + b'\xff'


def fix(source):
    target = bytearray(source)
    for offset, caller, expected, line in LINES:
        original = source[offset:source.index(b'\xff', offset) + 1]
        reference = address(offset)
        if (sha(original) != expected or source[caller:caller+4] != reference
                or source.count(reference) != 1):
            raise ValueError(f'Unexpected Pallet message or caller at {offset:#x}')
        new = encode(line)
        if len(new) > len(original):
            raise ValueError(f'Overlong message at {offset:#x}')
        for name in (b'\xfd\x01', b'\xfd\x06'):
            if new.count(name) != original.count(name):
                raise ValueError(f'Changed name placeholders at {offset:#x}')
        target[offset:offset+len(original)] = new.ljust(len(original), b'\xff')
    return bytes(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--candidate-roms', type=Path)
    args = parser.parse_args()
    parents = json.loads((HERE.parent / 'gen1-4-varas-sevii/manifest.json').read_text())
    args.out.mkdir(parents=True, exist_ok=True)
    report = {}
    for edition in ('Normal', 'Hard'):
        filename = f'Pokemon-Journey-Gen1-4-{edition}.gba'
        source = (args.base / filename).read_bytes()
        if sha(source) != parents[edition]['rom_sha256']:
            raise ValueError(f'Expected {edition} from #210')
        target = fix(source)
        patch = bps(source, target)
        if len(source) != len(target) or apply(patch, source) != target:
            raise ValueError('Invalid patch')
        (args.out / (edition + '.bps')).write_bytes(patch)
        if args.candidate_roms:
            args.candidate_roms.mkdir(parents=True, exist_ok=True)
            path = args.candidate_roms / filename
            if path.resolve() == (args.base / filename).resolve():
                raise ValueError('Keep the input ROMs separate')
            path.write_bytes(target)
        report[edition] = dict(parent=sha(source), target=sha(target), bps=sha(patch))
    (args.out / 'validation.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
