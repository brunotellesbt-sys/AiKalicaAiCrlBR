"""Build the Porygon chapter on an authenticated Gen 1–4 parent ROM."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import tempfile
import textwrap

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / 'phione-frontier' / 'validation.json'
ROM_BASE = 0x08000000
START = 0x1ff0000
GROUPS = 0x1516a80
PORYGON = 0x4000 + 137
ARCEUS = 0x4000 + 493
CLIPBOARD = 341
CENTER = (15, 2)
HALL = (83, 11)

# (graphics, x, y, script, map-local visibility flag). Local IDs follow the
# map's existing actors. Keep the nurse's counter, doors and cave warps clear.
ACTORS = {
    CENTER: [(PORYGON, 10, 4, 'Friend', 5), (PORYGON, 10, 5, 'Friend', 6),
             (ARCEUS, 11, 4, 'Power', 7)],
    HALL: [(PORYGON, 13, 16, 'MemoryOne', 5), (PORYGON, 6, 12, 'MemoryTwo', 6),
           (PORYGON, 15, 6, 'MemoryThree', 7), (PORYGON, 10, 8, 'Audience', 8),
           (ARCEUS, 11, 8, 'Audience', 9), (CLIPBOARD, 11, 8, 'FoldedPage', 10)],
}
KEYS = [(4, 3, 'KeyLeft'), (5, 3, 'KeyMiddle'), (6, 3, 'KeyRight'), (9, 3, 'Printer')]


def pointer(rom, offset):
    return struct.unpack_from('<I', rom, offset)[0] - ROM_BASE


def map_header(rom, location, groups=GROUPS):
    group, index = location
    return pointer(rom, pointer(rom, groups + group * 4) + index * 4)


def encode_text(text):
    chars = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', range(0xbb, 0xd5)))
    chars.update(zip('abcdefghijklmnopqrstuvwxyz', range(0xd5, 0xef)))
    chars.update({' ': 0, '!': 0xab, '?': 0xac, '.': 0xad, '-': 0xae,
                  "'": 0xb4, ',': 0xb8, ':': 0xf0})
    lines = textwrap.wrap(text, width=29, break_long_words=False, break_on_hyphens=False)
    data = bytearray()
    for i, line in enumerate(lines):
        if i:
            data.append(0xfe if i % 2 else 0xfb)
        data.extend(chars[c] for c in line)
    return data + b'\xff'


def assemble(rom, groups=GROUPS):
    aliases = {}
    for name, location in [('OriginalCenterEntry', CENTER), ('OriginalCaveEntry', HALL)]:
        scripts = pointer(rom, map_header(rom, location, groups) + 8)
        assert rom[scripts] == 3
        aliases[name] = ROM_BASE + pointer(rom, scripts + 1)
    events = pointer(rom, map_header(rom, CENTER, groups) + 4)
    aliases['OriginalPatient'] = ROM_BASE + pointer(rom, pointer(rom, events + 4) + 24 + 16)
    source = '\n'.join(f'.set {name},{value}' for name, value in aliases.items())
    source += '\n' + (HERE / 'chapter.s').read_text()
    for name, value in json.loads((HERE / 'text.json').read_text()).items():
        source += '\nText_' + name + ':\n.byte ' + ','.join(map(str, encode_text(value))) + '\n'
    with tempfile.TemporaryDirectory() as td:
        folder = Path(td)
        (folder / 'chapter.s').write_text(source)
        for command in (['as', 'chapter.s', '-o', 'chapter.o'],
                        ['ld', '-e', '0', '-Ttext', hex(ROM_BASE + START), 'chapter.o', '-o', 'chapter.elf'],
                        ['objcopy', '-j', '.text', '-O', 'binary', 'chapter.elf', 'chapter.bin']):
            subprocess.run(command, cwd=folder, check=True)
        symbols = subprocess.check_output(['nm', 'chapter.elf'], cwd=folder, text=True)
        labels = {line.split()[2]: int(line.split()[0], 16) for line in symbols.splitlines() if len(line.split()) == 3}
        return bytearray((folder / 'chapter.bin').read_bytes()), labels


def build(base):
    digest = hashlib.sha256(base).hexdigest()
    parents = ((PARENT, GROUPS), (HERE.parent / 'avatar-coast-campaign/validation.json', 0x1516C90))
    for manifest, groups in parents:
        if digest in {row['rom_sha256'] for row in json.loads(manifest.read_bytes())['editions'].values()}:
            break
    else:
        raise ValueError('Expected a Gen 1–4 phione-frontier or avatar-coast-campaign ROM')
    rom = bytearray(base)
    data, labels = assemble(rom, groups)

    def allocate(raw):
        data.extend(bytes((-len(data)) % 4))
        address = ROM_BASE + START + len(data)
        data.extend(raw)
        return address

    for location in (CENTER, HALL):
        header = map_header(rom, location, groups)
        ev = pointer(rom, header + 4)
        events = bytearray(rom[ev:ev + 20])
        count = events[0]
        assert count == (4 if location == CENTER else 0)
        old = pointer(rom, ev + 4)
        actors = bytearray(rom[old:old+count*24])
        if location == CENTER:
            struct.pack_into('<I', actors, 24 + 16, labels['Patient'])
        for i, (gfx, x, y, script, flag) in enumerate(ACTORS[location], count + 1):
            actor = bytearray(24)
            struct.pack_into('<BHBhhBB', actor, 0, i, gfx, 0, x, y, 3, 8)
            struct.pack_into('<IH', actor, 16, labels[script], flag)
            actors.extend(actor)
        events[0] = len(actors) // 24
        struct.pack_into('<I', events, 4, allocate(actors))
        if location == CENTER:
            assert events[3] == 0
            keys = b''.join(struct.pack('<hhBB2xI', x, y, 0, 0, labels[name]) for x, y, name in KEYS)
            events[3] = len(KEYS)
            struct.pack_into('<I', events, 16, allocate(keys))
        struct.pack_into('<I', rom, header + 4, allocate(events))
        original = pointer(rom, header + 8)
        end = original
        while rom[end]:
            end += 5
        table = bytearray(rom[original:end+1])
        assert table[0] == 3
        struct.pack_into('<I', table, 1, labels['CenterEntry' if location == CENTER else 'CaveEntry'])
        struct.pack_into('<I', rom, header + 8, allocate(table))
    assert rom[START:START+len(data)] == b'\xff' * len(data)
    rom[START:START+len(data)] = data
    return rom, labels


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('target', type=Path)
    args = parser.parse_args()
    if args.source.resolve() == args.target.resolve():
        parser.error('The destination must differ from the input')
    result, _ = build(args.source.read_bytes())
    args.target.write_bytes(result)
    print(hashlib.sha256(result).hexdigest(), args.target)
