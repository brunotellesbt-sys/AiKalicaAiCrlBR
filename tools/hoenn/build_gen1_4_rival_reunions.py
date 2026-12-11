#!/usr/bin/env python3
"""Build the Gen 1–4 rival reunions after 19, 20 and 21 total badges."""

import argparse
import json
from pathlib import Path
import struct
import subprocess
import tempfile

from build_gen1_4_good_rod import (
    BASE, EventScripts, RESULT, address, apply, bps, connected, map_header, pointer, sha,
)
from build_gen1_4_third_rival import (
    DIFFICULTY_HOOK, GCC_FLAGS, SPRITE_HOOK, TRAINER_BANK, TRAINER_RECORD_SIZE, encode_name,
)

PAYLOAD = 0x4ED000
FIRST_TRAINER = 1316
HIDE_FLAG = 0x001E
CAMPAIGN_MANIFEST = Path(__file__).resolve().parents[2] / 'mods/hoenn/gen1-4-lavender-campaign/validation.json'
# Exact #178 candidates with the updated gym gates from #176.
GATE_PARENT = {
    'Normal': 'ea6f0b53062b8968f54263b4cda1286bfca9ab0232361e455e8b4c9be8e709d8',
    'Hard': '749f8388488f4a65eb59370b7ac00bbc1659fb1fd35ac8d21d51d72d50d4c090',
}
STOPS = (
    ('PalletTown_Frlg', 0x2500, (21, 24), (20, 24), 19, 0,
     'The stadium has its crowd.\nHere we can hear the sea.',
     'There is more training near\nthe DEWFORD landing.'),
    ('Route107', 0x0016, (1, 5), (1, 4), 20, 2,
     'The currents change here.\nI change my team too.',
     'The path out of FUCHSIA\nis another good stop.'),
    ('Route19_Frlg', 0x2525, (1, 16), (2, 16), 21, 0,
     'The sea is quiet here.\nHow about one more duel?',
     'Sailors talk of the old\nwreck east of DEWFORD.'),
)
TEAMS = (
    ('Red', ((3, 18, 26, 143, 131), (3, 18, 26, 59, 143, 131), (3, 18, 26, 59, 143))),
    ('Leaf', ((6, 45, 53, 57, 36), (6, 45, 53, 57, 36, 135), (6, 45, 53, 36, 135))),
    ('Brendan', ((254, 286, 277, 295, 310), (254, 286, 277, 295, 310, 330), (254, 286, 295, 310, 330))),
    ('May', ((260, 264, 282, 279, 306), (260, 264, 282, 279, 306, 359), (260, 264, 282, 306, 359))),
)


def compile_runtime(toolchain):
    with tempfile.TemporaryDirectory(prefix='rival-reunions-') as temp:
        folder = Path(temp)
        entries = [f'    {{{map_id:#06x}, {badges}, {rival}}},'
                   for _, map_id, _, _, badges, rival, _, _ in STOPS]
        (folder / 'reunion_stops.inc').write_text(
            '\n'.join(['static const struct Stop sStops[] = {', *entries, '};', '']))
        elf, binary = folder / 'reunions.elf', folder / 'reunions.bin'
        subprocess.run(
            [toolchain / 'arm-none-eabi-gcc', f'-B{toolchain}/', *GCC_FLAGS, f'-I{folder}',
             '-Wl,--build-id=none', '-Wl,-e,ReunionInfo', f'-Wl,-Ttext={BASE + PAYLOAD:#x}',
             Path(__file__).with_name('rival_reunions.c'), '-o', elf], check=True)
        subprocess.run([toolchain / 'arm-none-eabi-objcopy', '-O', 'binary',
                        '-j', '.text', '-j', '.rodata', elf, binary], check=True)
        symbols = {}
        for line in subprocess.check_output([toolchain / 'arm-none-eabi-nm', elf], text=True).splitlines():
            value, kind, name = line.split()
            if kind == 'T':
                symbols[name] = int(value, 16) - BASE
        return binary.read_bytes(), symbols


def trainer_entries(source, target, payload, hard):
    iv = 22 if hard else 16
    for hero, (name, groups) in enumerate(TEAMS):
        for stage, species in enumerate(groups):
            index = FIRST_TRAINER + 3 * hero + stage
            offset = TRAINER_BANK + TRAINER_RECORD_SIZE * index
            if source[offset:offset + TRAINER_RECORD_SIZE] != bytes(TRAINER_RECORD_SIZE):
                raise ValueError(f'Alternate trainer slot {index} is occupied')
            entry = bytearray(TRAINER_RECORD_SIZE)
            struct.pack_into('<IIII', entry, 0, 7, 0, BASE + PAYLOAD + len(payload), 0)
            entry[28] = 0x32  # Rival
            struct.pack_into('<HH', entry, 30, (len(species) << 11) | ((hero % 2) << 5), 3 + hero)
            encoded = encode_name(name)
            entry[34:34 + len(encoded)] = encoded
            target[offset:offset + TRAINER_RECORD_SIZE] = entry
            level = (53, 57, 55)[stage] + 2 * hard
            for slot, mon in enumerate(species):
                party = bytearray(36)
                struct.pack_into('<I', party, 8, sum(iv << (5 * stat) for stat in range(6)))
                struct.pack_into('<H', party, 20, mon)
                party[26:30] = bytes((level - slot % 3, 0x1C, 0, 0x60))
                payload.extend(party)


def build_scripts(start, symbols):
    s = EventScripts(start)
    for index, (*_, intro, hint) in enumerate(STOPS):
        s.label(f'actor_{index}')
        s.raw('6a 5a')  # lock, faceplayer
        s.jump('23', symbols['ReunionInfo'] | 1)
        s.eq(RESULT, 0, 'finish')
        s.eq(RESULT, 2, f'won_{index}')
        s.message(f'intro_{index}')
        s.jump('0f 00', 'challenge')
        s.raw('09 05 68')  # yes/no, closemessage
        s.eq(RESULT, 0, 'finish')
        s.jump('23', symbols['ReunionBattleStart'] | 1)
        s.eq(RESULT, 0, 'finish')
        s.raw('27')  # waitstate
        s.eq(RESULT, 3, 'lost')
        s.label(f'won_{index}')
        s.message(f'hint_{index}')
        s.jump('05', 'finish')
        s.text(f'intro_{index}', intro)
        s.text(f'hint_{index}', hint)
    s.label('lost')
    s.message('retry')
    s.label('finish')
    s.raw('6c 02')  # release, end
    s.label('challenge')
    s.raw('fd 02 fe')  # Rival name, line break
    s.text('challenge_body', 'Ready for a rematch?')
    s.text('retry', 'Come back for a rematch\nwhen you are ready.')
    return s


def append(payload, data):
    offset = PAYLOAD + len(payload)
    payload.extend(data)
    return offset


def append_aligned(payload, data):
    payload.extend(bytes(-len(payload) % 4))
    return append(payload, data)


def add_visibility(source, target, header, payload, runtime):
    offset = pointer(source, header + 8)
    scripts = []
    while source[offset]:
        kind = source[offset]
        scripts.append((kind, pointer(source, offset + 1)))
        offset += 5
    transition_type = 3
    transitions = [script for kind, script in scripts if kind == transition_type]
    if len(transitions) > 1:
        raise ValueError('Unexpected duplicate map transition script')
    existing = transitions[0] if transitions else None
    transition = b'\x23' + address(runtime | 1)
    transition += b'\x05' + address(existing) if existing is not None else b'\x02'
    new = append(payload, transition)
    if existing is None:
        scripts.append((transition_type, new))
    table = b''.join(bytes([kind]) + address(new if kind == transition_type else script)
                     for kind, script in scripts) + b'\x00'
    target[header + 8:header + 12] = address(append(payload, table))


def add_actor(source, target, payload, scripts, index):
    name, map_id, tile, approach, threshold, rival, _, _ = STOPS[index]
    header = map_header(source, map_id)
    events = pointer(source, header + 4)
    count = source[events]
    original = pointer(source, events + 4)
    actors = source[original:original + count * 24]
    warps = pointer(source, events + 8)
    blocked = {struct.unpack_from('<hh', actors, i + 4) for i in range(0, len(actors), 24)}
    doors = {struct.unpack_from('<hh', source, warps + 8 * i) for i in range(source[events + 1])}
    if any(struct.unpack_from('<H', actors, i + 20)[0] == HIDE_FLAG for i in range(0, len(actors), 24)):
        raise ValueError(f'{name}: rival visibility flag is already used')
    layout = pointer(source, header)
    width, height = struct.unpack_from('<II', source, layout)
    grid = pointer(source, layout + 12)
    words = struct.unpack_from(f'<{width * height}H', source, grid)
    free = {(i % width, i // width) for i, block in enumerate(words) if block & 0xFC00 == 0x3000} - blocked
    if not {tile, approach} <= free - doors or connected(approach, free) - {tile} != connected(approach, free - {tile}):
        raise ValueError(f'{name}: rival would interfere with access')

    actor = bytearray(24)
    local = max(actors[::24]) + 1
    token = 0x3EFC if rival == 0 else 0x3EFB
    struct.pack_into('<BHxhhBB', actor, 0, local, token, *tile, 3, 8)
    actor[16:20] = address(scripts.labels[f'actor_{index}'])
    struct.pack_into('<H', actor, 20, HIDE_FLAG)
    clone = bytearray(source[events:events + 20])
    clone[0] += 1
    clone[4:8] = address(append_aligned(payload, actors + actor))
    target[header + 4:header + 8] = address(append_aligned(payload, clone))
    return dict(map=name, map_id=map_id, tile=tile, approach=approach, badges=threshold, rival_slot=rival, local_id=local)


def transform(source, runtime, symbols, hard):
    if source[SPRITE_HOOK:SPRITE_HOOK + 8].hex() != '004b184739844e08':
        raise ValueError('Unexpected port graphics hook from #174')
    if source[DIFFICULTY_HOOK:DIFFICULTY_HOOK + 8].hex() != '004b184755824e08':
        raise ValueError('Unexpected port trainer bank hook from #174')
    target = bytearray(source)
    payload = bytearray(runtime)
    payload.extend(bytes(-len(payload) % 4))
    trainer_entries(source, target, payload, hard)
    scripts = build_scripts(PAYLOAD + len(payload), symbols)
    payload.extend(scripts.resolve())
    stops = []
    for i, (_, map_id, *_) in enumerate(STOPS):
        stops.append(add_actor(source, target, payload, scripts, i))
        add_visibility(source, target, map_header(source, map_id), payload, symbols['ReunionVisibility'])
    end = PAYLOAD + len(payload)
    if source[PAYLOAD:end] != bytes(len(payload)):
        raise ValueError('Reunion payload overlaps occupied ROM data')
    target[PAYLOAD:end] = payload
    for hook, name in ((SPRITE_HOOK, 'ReunionGraphics'), (DIFFICULTY_HOOK, 'ReunionTrainerBank')):
        target[hook:hook + 8] = bytes.fromhex('004b1847') + address(symbols[name] | 1)
    return bytes(target), stops, len(payload)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', required=True, type=Path, help='Directory with #178 candidates, optionally including #176')
    parser.add_argument('--toolchain', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--candidate-roms', type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    if args.candidate_roms:
        args.candidate_roms.mkdir(parents=True, exist_ok=True)
    runtime, symbols = compile_runtime(args.toolchain.resolve())
    output = {}
    campaign = json.loads(CAMPAIGN_MANIFEST.read_text())
    for edition, data in campaign.items():
        title = f'Pokemon-Journey-Gen1-4-{edition}'
        source = (args.base / (title + '.gba')).read_bytes()
        input_hash = sha(source)
        accepted = {data['rom_sha256']: '#178', GATE_PARENT[edition]: '#178 + #176'}
        if input_hash not in accepted:
            raise ValueError(f'Unexpected #178 or #178 + #176 input for {edition}')
        rom, sites, size = transform(source, runtime, symbols, edition == 'Hard')
        patch = bps(source, rom)
        if apply(patch, source) != rom:
            raise ValueError(f'BPS round trip failed for {edition}')
        filename = title + '-rival-reunions.bps'
        (args.out / filename).write_bytes(patch)
        if args.candidate_roms:
            (args.candidate_roms / (title + '.gba')).write_bytes(rom)
        output[edition] = dict(parent=accepted[input_hash], input_sha256=input_hash, output_sha256=sha(rom),
                               patch=filename, patch_sha256=sha(patch))
    manifest = dict(sites=sites, editions=output, teams=dict(TEAMS),
                    save_var='0x407F', payload_offset=hex(PAYLOAD), payload_size=size)
    (args.out / 'validation.json').write_text(json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__':
    main()
