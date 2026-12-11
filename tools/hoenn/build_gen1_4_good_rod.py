#!/usr/bin/env python3
"""Build the Gen 1–4 family Good Rod candidate from the public campaign ROMs."""

import argparse
from collections import deque
import hashlib
import json
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools' / 'rom_hacks'))
sys.path.insert(0, str(ROOT / 'tools' / 'unova'))
from bps import apply
from remove_hm_walls import bps

BASE = 0x08000000
PAYLOAD = 0x1FE3800
COAST_PAYLOAD = 0x4EA000
MAP_GROUPS = 0x1516C90
FAMILY_HOMES = 0x8A9E7C
PUBLIC = {
    'Normal': 'bb152f6414d0deb4bf235e376fac3f9fc8fb898f62afd7869da724d011fe57da',
    'Hard': 'b2b30bdf5003f66ac2a8b6cd7eb5090b600ebbfc6b479fd060c9a96fa54c9be5',
}
COAST = {
    'Normal': 'cb5e43dc0370621bed749b60bc256db178b71631e098b070c42be1d8ed39d7e5',
    'Hard': 'f2738c41be17624735c3417280dc5e119471e169bb2b67e101f716364a2dc526',
}
GOOD_ROD = 0x02C6
STARTER_RECEIVED = 0x0B56
ROUTE118_GIFT = 0x00E3
FUCHSIA_GIFT = 0x1173
RESULT = 0x800D
FAMILY_HOME = 0x40F7
START_REGION = 0x40FD
FAMILY_SCRIPT = 0x3E8701
WALLY_RETURN = 0x2BE73E
NORMAN_TALK = 0x2BE766
DONORS = (
    (0x2AC81B, '6a5a2be30006017bc82a08', 0x2AC87B),
    (0x361623, '6a5a2b731106014b163608', 0x36164B),
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def half(*values):
    return struct.pack('<' + 'H' * len(values), *values)


def address(offset):
    return struct.pack('<I', BASE + offset)


def u32(data, offset):
    return struct.unpack_from('<I', data, offset)[0]


class EventScripts:
    """Emit native field script commands and resolve their ROM pointers."""

    def __init__(self, start=PAYLOAD):
        self.start = start
        self.data = bytearray()
        self.labels = {}
        self.references = []

    def label(self, name):
        self.labels[name] = self.start + len(self.data)

    def raw(self, data):
        self.data.extend(bytes.fromhex(data) if isinstance(data, str) else data)

    def jump(self, command, target):
        self.raw(command)
        if isinstance(target, int):
            self.raw(address(target))
        else:
            self.references.append((len(self.data), target))
            self.raw(bytes(4))

    def eq(self, var, value, target, then='06'):
        self.raw(b'\x21' + half(var, value))  # compare_var_to_value
        self.jump(then + ' 01', target)

    def message(self, target):
        self.jump('0f 00', target)  # loadword 0
        self.raw('09 04 68')  # callstd MSGBOX_DEFAULT, closemessage

    def text(self, name, value):
        self.label(name)
        alphabet = {' ': 0, '!': 0xAB, '?': 0xAC, '.': 0xAD, ',': 0xB8, '\n': 0xFE}
        alphabet.update({chr(65 + i): 0xBB + i for i in range(26)})
        alphabet.update({chr(97 + i): 0xD5 + i for i in range(26)})
        self.raw(bytes(alphabet[c] for c in value) + b'\xff')

    def resolve(self):
        for offset, label in self.references:
            self.data[offset:offset + 4] = address(self.labels[label])
        return self.data


def make_scripts(start):
    s = EventScripts(start)
    s.label('owns_rod')
    # Read both original donor flags, plus the Bag and PC from older saves.
    for flag in (ROUTE118_GIFT, FUCHSIA_GIFT):
        s.raw(b'\x2b' + half(flag))  # checkflag
        s.jump('06 01', 'owns_yes')
    for check in (0x47, 0x4A):  # checkitem, checkpcitem
        s.raw(bytes([check]) + half(GOOD_ROD, 1))
        s.eq(RESULT, 1, 'owns_yes')
    s.raw(b'\x16' + half(RESULT, 0) + b'\x03')
    s.label('owns_yes')
    s.raw(b'\x16' + half(RESULT, 1) + b'\x03')

    s.label('father_gift')
    s.raw(b'\x2b' + half(STARTER_RECEIVED))
    s.jump('06 00', 'return')  # checkflag, goto_if_unset
    s.jump('04', 'owns_rod')
    s.eq(RESULT, 1, 'return')
    s.message('offer')
    # Use the same item-acquisition script and fanfare as the Route 118 donor.
    s.raw(b'\x1a' + half(0x8000, GOOD_ROD) + b'\x1a' + half(0x8001, 1) + b'\x09\x00')
    s.eq(RESULT, 0, 'bag_full')
    s.raw(b'\x29' + half(ROUTE118_GIFT) + b'\x29' + half(FUCHSIA_GIFT))
    s.label('return')
    s.raw('03')
    s.label('bag_full')
    s.message('retry')
    s.raw('03')

    s.label('family')
    s.raw('6a 5a 25 7f 02')  # lock, faceplayer, JourneyFamilyInfo
    s.eq(RESULT, 2, 'family_father')
    s.jump('05', FAMILY_SCRIPT + 5)
    s.label('family_father')
    s.jump('04', 'father_gift')
    s.raw('25 7f 02')  # restore the family role for the existing gifts
    s.jump('05', FAMILY_SCRIPT + 5)

    s.label('home_visitor')
    s.raw('6a 5a')
    s.jump('04', 'father_gift')
    s.message('farewell')
    s.raw('6c 02')
    s.label('pallet_visitor')
    s.eq(FAMILY_HOME, 1, 'home_visitor')
    s.eq(FAMILY_HOME, 0, 'pallet_default')
    s.jump('05', 'pallet_neighbor')
    s.label('pallet_default')
    s.eq(START_REGION, 0, 'pallet_neighbor')
    s.jump('05', 'home_visitor')
    s.label('pallet_neighbor')
    s.raw('6a 5a')
    s.message('neighbor')
    s.raw('6c 02')

    s.label('norman_gift')
    s.eq(START_REGION, 0, 'hoenn_home')
    s.raw('03')
    s.label('hoenn_home')
    s.eq(FAMILY_HOME, 0, 'father_gift')
    s.eq(FAMILY_HOME, 17, 'father_gift')
    s.raw('03')
    s.label('wally_return')
    s.jump('04', 'norman_gift')
    s.raw('16 85 40 06 00 6b 02')  # original state and script exit
    s.label('norman_talk')
    s.jump('04', 'norman_gift')
    s.jump('04', 0x3E1FDF)
    s.jump('05', NORMAN_TALK + 5)

    for index, (original, _, already) in enumerate(DONORS):
        s.label(f'donor{index}')
        s.raw('6a 5a')
        s.jump('04', 'owns_rod')
        s.eq(RESULT, 1, already)
        s.jump('05', original + 11)

    s.text('offer', 'Here, take this GOOD ROD.\nTry it on your journey!')
    s.text('retry', 'Make room in your BAG.\nI will keep the rod for you.')
    s.text('farewell', 'Come home anytime.\nHave a good journey!')
    s.text('neighbor', 'Have a good journey!')
    return s


def pointer(data, at):
    offset = u32(data, at) - BASE
    if not 0 <= offset < len(data):
        raise ValueError(f'Invalid native ROM pointer at {at:#x}')
    return offset


def map_header(source, map_id):
    group = pointer(source, MAP_GROUPS + 4 * (map_id >> 8))
    return pointer(source, group + 4 * (map_id & 255))


def neighbors(tile):
    x, y = tile
    return ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))


def connected(start, floor):
    queue = deque([start])
    reached = {start}
    while queue:
        for tile in neighbors(queue.popleft()):
            if tile in floor and tile not in reached:
                reached.add(tile)
                queue.append(tile)
    return reached


def add_visitor(source, target, script, map_id, home_index):
    header = map_header(source, map_id)
    events = pointer(source, header + 4)
    objects = pointer(source, events + 4)
    count = source[events]
    existing = source[objects:objects + count * 24]
    occupied = {struct.unpack_from('<hh', existing, 24 * i + 4) for i in range(count)}
    warps = pointer(source, events + 8)
    entrances = {struct.unpack_from('<hh', source, warps + 8 * i)
                 for i in range(source[events + 1])}
    layout = pointer(source, header)
    width, height = struct.unpack_from('<II', source, layout)
    grid = pointer(source, layout + 12)
    blocks = struct.unpack_from(f'<{width * height}H', source, grid)
    floor = {(i % width, i // width) for i, block in enumerate(blocks) if block & 0xFC00 == 0x3000}
    kanto = home_index < 17
    tile = (2, 4) if kanto else (9, 4)
    available = floor - occupied
    if tile not in available - entrances:
        raise ValueError(f'Family home {home_index}: unexpected floor, spawn or warp')
    access = {p for warp in entrances for p in (warp, *neighbors(warp))} & (available - {tile})
    before = connected(tile, available)
    walkable_approaches = set(neighbors(tile)) & (available - entrances)
    if not walkable_approaches:
        raise ValueError(f'Family home {home_index}: no tile from which to talk to the visitor')
    after = connected(min(walkable_approaches), available - {tile})
    if before - {tile} != after or not after & access:
        raise ValueError(f'Family home {home_index}: placement interferes with access')

    local_id = 1 + max(existing[::24])
    graphics = 0x104 if kanto else 0x13  # existing father sprites in Viridian and Petalburg
    entry = bytearray(24)
    struct.pack_into('<BH', entry, 0, local_id, graphics)
    struct.pack_into('<hhBB', entry, 4, *tile, 3, 8)  # elevation 3, idle facing down
    entry[16:20] = address(script.labels['pallet_visitor' if home_index == 1 else 'home_visitor'])
    new_objects = script.start + len(script.data)
    script.raw(existing + entry)
    new_events = script.start + len(script.data)
    event_record = bytearray(source[events:events + 20])
    event_record[0] = count + 1
    event_record[4:8] = address(new_objects)
    script.raw(event_record)
    target[header + 4:header + 8] = address(new_events)
    return dict(home=home_index, map=f'{map_id:04x}', added=True, local_id=local_id,
                position=tile, reachable_floor=len(after))


def coast_candidate(public, edition):
    patch = ROOT / 'mods' / 'hoenn' / 'atlas-reef-seams' / f'{edition}-atlas-campaign.bps'
    coast = apply(patch.read_bytes(), public)
    if sha(coast) != COAST[edition]:
        raise ValueError(f'Unexpected PR #169 candidate for {edition}')
    return coast


def transform(source):
    digest = sha(source)
    if digest in PUBLIC.values():
        start, fill = PAYLOAD, 0xFF
    elif digest in COAST.values():
        # The coast patch uses the old payload. Both verified binaries select
        # the Normal trainer bank, leaving this part of the Easy bank empty.
        if source[0x112148:0x11214C].hex() != '01207047':
            raise ValueError('Unexpected active trainer bank')
        start, fill = COAST_PAYLOAD, 0x00
    else:
        raise ValueError('Expected an authenticated Gen 1–4 campaign ROM')
    if u32(source, 0x174380) != STARTER_RECEIVED:
        raise ValueError('Unexpected native starter flag')
    script = make_scripts(start)
    target = bytearray(source)

    def redirect(at, expected, label):
        old = bytes.fromhex(expected)
        if source[at:at + len(old)] != old:
            raise ValueError(f'Unexpected field script at {at:#x}')
        target[at:at + len(old)] = b'\x05' + address(script.labels[label]) + bytes(len(old) - 5)

    redirect(FAMILY_SCRIPT, '6a5a257f02', 'family')
    redirect(WALLY_RETURN, '16854006006b02', 'wally_return')
    redirect(NORMAN_TALK, '04df1f3e08', 'norman_talk')
    for index, (original, expected, _) in enumerate(DONORS):
        redirect(original, expected, f'donor{index}')

    while len(script.data) % 4:
        script.raw('ff')
    placements = []
    for index in range(1, 32):
        at = FAMILY_HOMES + 12 * (index - 1)
        _, living, _, _, people, second, third = struct.unpack_from('<4H3Bx', source, at)
        if not 1 <= people <= 3:
            raise ValueError(f'Bad family home record {index}')
        if index == 17:
            placements.append(dict(home=index, source='Norman', added=False))
        elif 2 in (second, third):
            placements.append(dict(home=index, map=f'{living:04x}', local_id=2 if second == 2 else 3,
                                   added=False))
        else:
            placements.append(add_visitor(source, target, script, living, index))
    payload = script.resolve()
    if source[start:start + len(payload)] != bytes([fill]) * len(payload):
        raise ValueError('Good Rod payload would overwrite existing ROM data')
    target[start:start + len(payload)] = payload
    return bytes(target), placements, len(payload)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', required=True, type=Path, help='Directory with both public Gen 1–4 ROMs')
    parser.add_argument('--out', required=True, type=Path, help='Directory for BPS patches and manifest')
    parser.add_argument('--coast', action='store_true', help='Build against the coast/Atlas candidate from PR #169')
    parser.add_argument('--candidate-roms', type=Path, help='Optional local directory for emulator candidates')
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    if args.candidate_roms:
        args.candidate_roms.mkdir(parents=True, exist_ok=True)
    editions = {}
    for edition, digest in PUBLIC.items():
        name = f'Pokemon-Journey-Gen1-4-{edition}'
        source = (args.base / (name + '.gba')).read_bytes()
        if sha(source) != digest:
            raise ValueError(f'Unexpected base for {edition}')
        if args.coast:
            source = coast_candidate(source, edition)
            digest = COAST[edition]
        result, placements, payload_size = transform(source)
        patch = bps(source, result)
        if apply(patch, source) != result:
            raise ValueError(f'BPS verification failed for {edition}')
        filename = name + '-good-rod.bps'
        (args.out / filename).write_bytes(patch)
        if args.candidate_roms:
            (args.candidate_roms / (name + '.gba')).write_bytes(result)
        editions[edition] = dict(parent_sha256=digest, rom_sha256=sha(result), patch=filename,
                                 patch_sha256=sha(patch))
    manifest = dict(editions=editions, placements=placements, payload_offset=f'{COAST_PAYLOAD if args.coast else PAYLOAD:x}',
                    payload_size=payload_size)
    (args.out / 'validation.json').write_text(json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__':
    main()
