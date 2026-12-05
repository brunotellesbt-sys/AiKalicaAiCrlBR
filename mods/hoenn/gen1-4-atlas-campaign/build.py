"""Rebuild the approved six-cut Atlas on a homologated Gen 1–4 campaign."""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import struct
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
PACKS = HERE.parent
BASE = 0x08000000
HOOK = 0x1ff1200
BACKGROUND = 0x1ff2000
MOVES = 0x1ff9000


def checked(raw, expected, label):
    if sha256(raw).hexdigest() != expected:
        raise ValueError(f'Unexpected SHA-256 for {label}')
    return raw


def assemble(name, prefix):
    with tempfile.TemporaryDirectory() as directory:
        obj = Path(directory) / (name + '.o')
        raw = Path(directory) / (name + '.bin')
        subprocess.run([prefix + 'as', '-o', obj, HERE / (name + '.s')], check=True)
        subprocess.run([prefix + 'objcopy', '-O', 'binary', '-j', '.text', obj, raw], check=True)
        return raw.read_bytes()


def build(campaign, atlas, elf, edition, prefix='arm-none-eabi-'):
    filename = f'Pokemon-Journey-Gen1-4-{edition}.gba'
    joint = json.loads((PACKS / 'gen1-4-joint/validation.json').read_bytes())['editions'][edition]
    approved = json.loads((PACKS / 'atlas-approved-routes/validation.json').read_bytes())
    checked(campaign, joint['rom_sha256'], 'campaign')
    checked(elf.read_bytes(), joint['elf_sha256'], 'campaign symbols')
    checked(atlas, approved['editions'][filename]['rom_sha256'], 'atlas')
    addresses = defaultdict(list)
    for line in subprocess.check_output([prefix + 'nm', '-n', elf], text=True).splitlines():
        fields = line.split()
        if len(fields) == 3:
            addresses[fields[2]].append(int(fields[0], 16) - BASE)
    result = bytearray(campaign)

    def replace(offset, before, after):
        if len(before) != len(after) or result[offset:offset + len(before)] != before:
            raise ValueError(f'Unexpected campaign data at {offset:#x}')
        result[offset:offset + len(after)] = after

    def allocate(offset, data):
        replace(offset, b'\xff' * len(data), data)

    for name, row in approved['builds']['4']['blocks'].items():
        start, size = row['offset'], row['size']
        data = checked(atlas[start:start + size], row['sha256'], name)
        if name == 'sJourneyPrunedRouteMoves':
            offset, = addresses[name]
            if campaign[offset:offset + 877 * 12] != data[:877 * 12] or len(data) != 1585 * 12:
                raise ValueError('Historical migration rows differ')
            allocate(MOVES, data)
        elif name == 'sAtlasBackground':
            allocate(BACKGROUND, data)
        else:
            # The menu and the Pokédex link separate copies of the chart.
            symbol = name + '_Layout_Blockdata' if name.startswith('JourneyAtlas') else name
            offsets = addresses[symbol]
            if len(offsets) != (2 if name in ('sWorldDetailPixels', 'sWorldPalette', 'sWorldTilemap', 'sWorldTiles') else 1):
                raise ValueError(f'Unexpected symbol count for {symbol}')
            for offset in offsets:
                result[offset:offset + size] = data

    # The optimizer folds the midpoint map into the binary search. The exact
    # #158 routine shares the campaign instructions and has updated literals.
    approved_bg = approved['builds']['4']['blocks']['sAtlasBackground']['offset']
    lookup, = addresses['JourneyAtlasBackground']
    lookup &= ~1
    literals = atlas.index(struct.pack('<I', BASE + approved_bg)) - 8
    if atlas[literals-188:literals] != campaign[lookup:lookup+188]:
        raise ValueError('Different background lookup implementation')
    replace(lookup + 188, struct.pack('<III', 5390, 0x5c55, BASE + addresses['sAtlasBackground'][0]),
            atlas[literals:literals+8] + struct.pack('<I', BASE + BACKGROUND))

    allocate(HOOK, assemble('migration', prefix))
    # Preserve the version-8 and version-9 migration paths and the native
    # move application. Version 9 consults only the appended 708 rows.
    replace(0x187f78, bytes.fromhex('f0b500250002174c174f0143'),
            bytes.fromhex('f0b5014c2047c046') + struct.pack('<I', BASE + HOOK + 1))
    replace(0x187fe4, struct.pack('<I', BASE + addresses['sJourneyPrunedRouteMoves'][0] + 4),
            struct.pack('<I', BASE + MOVES + 4))
    replace(0x188d38, b'\x08\x28', b'\x09\x28')
    replace(0x189030, b'\x09\x21', b'\x0a\x21')
    replace(0x189478, bytes.fromhex('0126774be918774a'),
            bytes.fromhex('004b1847') + struct.pack('<I', BASE + HOOK + 0x81))
    return repair_matt(bytes(result), prefix)


def repair_matt(cartridge, prefix='arm-none-eabi-'):
    """Repair Mossdeep/Aqua Hideout ordering in the Gen 1–4 Atlas campaign."""
    result = bytearray(cartridge)
    code = 0x1ff1400
    script = assemble('matt', prefix)

    def call(offset):
        return b'\x04' + struct.pack('<I', BASE + code + offset) + b'\0'

    edits = [
        (code, b'\xff' * len(script), script),
        (0x150897c, struct.pack('<I', 0x082ee6e5), struct.pack('<I', BASE + code)),
        (0x2da707, bytes.fromhex('299c032a6503'), call(0x20)),
        (0x2ee7a5, bytes.fromhex('297000295403'), call(0x40)),
    ]
    for offset, expected, data in edits:
        if result[offset:offset + len(expected)] != expected:
            raise ValueError(f'Unexpected Matt event data at {offset:#x}')
        result[offset:offset + len(expected)] = data
    return bytes(result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('edition', choices=('Normal', 'Hard'))
    parser.add_argument('campaign', type=Path)
    parser.add_argument('elf', type=Path)
    parser.add_argument('atlas', type=Path)
    parser.add_argument('destination', type=Path)
    parser.add_argument('--prefix', default='arm-none-eabi-')
    args = parser.parse_args()
    rom = build(args.campaign.read_bytes(), args.atlas.read_bytes(), args.elf, args.edition, args.prefix)
    with args.destination.open('xb') as out:
        out.write(rom)
    print(sha256(rom).hexdigest(), args.destination)
