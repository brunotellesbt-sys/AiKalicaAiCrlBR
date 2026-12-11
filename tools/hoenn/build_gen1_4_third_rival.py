#!/usr/bin/env python3
"""Rebuild the first playable third-rival circuit for Gen 1–4 Normal and Hard."""

import argparse
import json
from pathlib import Path
import struct
import subprocess
import tempfile

from build_gen1_4_good_rod import (
    BASE, COAST, EventScripts, PUBLIC, RESULT, address, apply, bps, coast_candidate,
    connected, map_header, pointer, sha, transform as build_good_rod, u32,
)

PAYLOAD = 0x4E8000
SPRITE_HOOK = 0x17946C
DIFFICULTY_HOOK = 0x112148
TRAINER_BANK = 0x4DBC78
FIRST_TRAINER = 1300
TRAINER_RECORD_SIZE = 52
CIRCUIT_SPRITE = 0x3EFD
SITES = (
    ('VermilionCity_Frlg', 0x2505, (22, 32), (23, 32),
     'I took the long way here.\nComparison beats guessing!'),
    ('SlateportCity', 0x0001, (26, 14), (26, 15),
     'KANTO and HOENN train\nso differently. Show me!'),
    ('OneIsland_TreasureBeach_Frlg', 0x252E, (28, 6), (27, 6),
     'The ferry was practice too.\nI learned to change plans.'),
    ('JourneyRoute12Shipyard', 0x4C11, (13, 42), (12, 42),
     'Boats keep moving here.\nSo do we. Ready to battle?'),
)
HERO_TEAMS = (
    ('Red', ((1, 16), (1, 25), (2, 25, 17), (2, 25, 17, 12))),
    ('Leaf', ((4, 43), (4, 52), (5, 52, 43), (5, 52, 44, 56))),
    ('Brendan', ((252, 285), (252, 276), (253, 276, 285), (253, 276, 285, 293))),
    ('May', ((258, 263), (258, 280), (259, 280, 263), (259, 281, 263, 278))),
)
GCC_FLAGS = ('-mthumb', '-mcpu=arm7tdmi', '-O2', '-ffreestanding', '-fno-builtin',
             '-fno-unwind-tables', '-fno-asynchronous-unwind-tables', '-nostdlib')


def compile_runtime(toolchain):
    with tempfile.TemporaryDirectory(prefix='third-rival-') as temp:
        elf = Path(temp) / 'third-rival.elf'
        binary = Path(temp) / 'third-rival.bin'
        subprocess.run([toolchain / 'arm-none-eabi-gcc', f'-B{toolchain}/', *GCC_FLAGS,
                        '-Wl,--build-id=none', '-Wl,-e,CircuitInfo', f'-Wl,-Ttext={BASE + PAYLOAD:#x}',
                        Path(__file__).with_name('third_rival.c'), '-o', elf], check=True)
        subprocess.run([toolchain / 'arm-none-eabi-objcopy', '-O', 'binary',
                        '-j', '.text', '-j', '.rodata', elf, binary], check=True)
        symbols = {}
        for line in subprocess.check_output([toolchain / 'arm-none-eabi-nm', elf], text=True).splitlines():
            value, kind, name = line.split()
            if kind == 'T':
                symbols[name] = int(value, 16) - BASE
        return binary.read_bytes(), symbols


def create_party(stage, species, hard):
    iv = 20 if hard else 12
    base_level = (8, 12, 17, 22)[stage] + int(hard)
    party = bytearray()
    for index, mon in enumerate(species):
        # Native normal ball behavior, random legal gender and default level-up moves.
        record = bytearray(36)
        struct.pack_into('<I', record, 8, sum(iv << (i * 5) for i in range(6)))
        struct.pack_into('<H', record, 20, mon)
        record[26:30] = bytes((max(5, base_level - index), 0x1C, 0, 0x60))
        party.extend(record)
    return party


def encode_name(name):
    return bytes(0xBB + ord(letter) - ord('A') for letter in name.upper()) + b'\xff'


def trainer_entries(payload, target, source, hard):
    for hero, (name, teams) in enumerate(HERO_TEAMS):
        for stage, species in enumerate(teams):
            entry = bytearray(52)
            struct.pack_into('<II', entry, 0, 7, 0)  # standard trainer AI
            struct.pack_into('<I', entry, 8, BASE + PAYLOAD + len(payload))
            entry[28] = 0x32  # native rival class
            struct.pack_into('<HH', entry, 30, (len(species) << 11) | ((hero % 2) << 5), 3 + hero)
            text = encode_name(name)
            entry[34:34 + len(text)] = text
            offset = TRAINER_BANK + TRAINER_RECORD_SIZE * (FIRST_TRAINER + 4 * hero + stage)
            if source[offset:offset + len(entry)] != bytes(len(entry)):
                raise ValueError('Reserved rival trainer bank is occupied')
            target[offset:offset + len(entry)] = entry
            payload.extend(create_party(stage, species, hard))


def scripts_at(start, symbols):
    s = EventScripts(start)

    def call_native(name):
        s.jump('23', symbols[name] | 1)

    for index in range(len(SITES)):
        s.label(f'site_{index}')
        s.raw('6a 5a')  # lock, faceplayer
        call_native('CircuitInfo')
        s.eq(RESULT, 4, 'already_won')
        s.eq(RESULT, 5, 'need_starter')
        s.message(f'place_{index}')
        s.jump('05', 'challenge')

    s.label('challenge')
    call_native('CircuitInfo')
    for stage in range(3):
        s.eq(RESULT, stage, f'ask_{stage}')
    s.jump('05', 'ask_3')

    for stage in range(4):
        s.label(f'ask_{stage}')
        s.jump('0f 00', f'challenge_text_{stage}')
        s.jump('05', 'offer')
    s.label('offer')
    # The regular yes/no textbox stores NO as zero when it closes.
    s.raw('09 05 68')
    s.eq(RESULT, 0, 'finish')
    call_native('CircuitBattleStart')
    # The engine's callnative continues to the next opcode in this frame.
    s.eq(RESULT, 0, 'finish')
    s.raw('27')  # waitstate
    s.eq(RESULT, 4, 'final_win')
    s.eq(RESULT, 5, 'loss')
    s.message('win')
    s.jump('05', 'finish')

    for label, text_name in (('already_won','already'), ('need_starter','starter'),
                             ('final_win','complete'), ('loss','try_again')):
        s.label(label)
        s.message(text_name)
        s.jump('05', 'finish')
    s.label('finish')
    s.raw('6c 02')  # release, end

    for index, (_, _, _, _, message) in enumerate(SITES):
        s.text(f'place_{index}', message)
    for stage, prompt in enumerate((
        'My first port duel. Ready?',
        'I changed my team. Ready?',
        'Try my new team?',
        'One last match. Ready?',
    )):
        s.label(f'challenge_text_{stage}')
        s.raw('fd 02 fe')  # The native rival name in STR_VAR_1, then a line break.
        s.text(f'challenge_body_{stage}', prompt)
    s.text('already', 'We trained here already.\nSee you at the other ports!')
    s.text('starter', 'Meet your first partner.\nThen we can battle!')
    s.text('win', 'Good battle! Look for me\nat the other ports.')
    s.text('complete', 'Four ports, four battles.\nWe made it across!')
    s.text('try_again', 'Come back whenever you\nwant another try.')
    return s


def add_site(source, target, payload, s, index):
    name, map_id, tile, approach, _ = SITES[index]
    header = map_header(source, map_id)
    events = pointer(source, header + 4)
    count = source[events]
    objects = pointer(source, events + 4)
    warps = pointer(source, events + 8)
    occupied = {struct.unpack_from('<hh', source, objects + 24 * i + 4) for i in range(count)}
    doors = {struct.unpack_from('<hh', source, warps + 8 * i) for i in range(source[events + 1])}
    layout = pointer(source, header)
    width, height = struct.unpack_from('<II', source, layout)
    grid = pointer(source, layout + 12)
    words = struct.unpack_from(f'<{width * height}H', source, grid)
    walkable = {(i % width, i // width) for i, block in enumerate(words) if block & 0xFC00 == 0x3000}
    free = walkable - occupied
    if tile not in free - doors or approach not in free - doors:
        raise ValueError(f'{name}: chosen actor or approach is unavailable')
    if connected(approach, free) - {tile} != connected(approach, free - {tile}):
        raise ValueError(f'{name}: actor would interrupt an existing route')

    existing = source[objects:objects + count * 24]
    local_id = 1 + max(existing[::24])
    event = bytearray(24)
    struct.pack_into('<BH', event, 0, local_id, CIRCUIT_SPRITE)
    struct.pack_into('<hhBB', event, 4, *tile, 3, 8)
    event[16:20] = address(s.labels[f'site_{index}'])
    actor_list = PAYLOAD + len(payload)
    payload.extend(existing + event)
    event_list = PAYLOAD + len(payload)
    header_events = bytearray(source[events:events + 20])
    header_events[0] += 1
    header_events[4:8] = address(actor_list)
    payload.extend(header_events)
    target[header + 4:header + 8] = address(event_list)
    return dict(map=name, group=map_id >> 8, number=map_id & 255, tile=tile, approach=approach,
                local_id=local_id)


def transform(source, edition, runtime, symbols):
    if sha(source) != COAST[edition]:
        raise ValueError(f'Expected the {edition} Gen 1–4 coast and Atlas candidate from PR #169')
    if source[SPRITE_HOOK:SPRITE_HOOK + 8].hex() != '464bf0b51a680504':
        raise ValueError('Unexpected native rival graphics routine')
    if u32(source, 0x16FFE0) != 1903 * TRAINER_RECORD_SIZE:
        raise ValueError('Unexpected trainer stride')
    # The following no-op Script_IncreaseDifficulty entry has no callers in this base.
    if source[DIFFICULTY_HOOK:DIFFICULTY_HOOK + 8].hex() != '012070477047c046':
        raise ValueError('Unexpected active trainer table')
    if u32(source, 0x16FFE4) != BASE + TRAINER_BANK:
        raise ValueError('Unexpected trainer table address')
    target = bytearray(source)
    payload = bytearray(runtime)
    while len(payload) % 4:
        payload.append(0xFF)
    trainer_entries(payload, target, source, edition == 'Hard')
    field = scripts_at(PAYLOAD + len(payload), symbols)
    payload.extend(field.resolve())
    while len(payload) % 4:
        payload.append(0xFF)
    sites = [add_site(source, target, payload, field, index) for index in range(len(SITES))]
    if source[PAYLOAD:PAYLOAD + len(payload)] != bytes(len(payload)):
        raise ValueError('Circuit payload would overwrite existing ROM data')
    target[PAYLOAD:PAYLOAD + len(payload)] = payload
    target[SPRITE_HOOK:SPRITE_HOOK + 8] = bytes.fromhex('004b1847') + address(symbols['CircuitGraphics'] | 1)
    target[DIFFICULTY_HOOK:DIFFICULTY_HOOK + 8] = (
        bytes.fromhex('004b1847') + address(symbols['CircuitTrainerBank'] | 1))
    return bytes(target), sites, len(payload)



def compose(base, circuit, rod):
    """Merge two verified ROM deltas, rejecting any incompatible overlapping byte."""
    result = bytearray(circuit)
    for offset in range(0, len(base), 4096):
        end = offset + 4096
        previous, first, second = base[offset:end], circuit[offset:end], rod[offset:end]
        if previous == second:
            continue
        if previous == first:
            result[offset:end] = second
            continue
        for index, (original, left, right) in enumerate(zip(previous, first, second)):
            if right == original:
                continue
            if left != original and left != right:
                raise ValueError(f'Circuit and Good Rod overlap at {offset + index:#x}')
            result[offset + index] = right
    return bytes(result)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base', type=Path, required=True, help='Directory of the public PR #161 ROMs')
    p.add_argument('--toolchain', type=Path, required=True, help='Directory of GNU Arm Embedded tools')
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--candidate-roms', type=Path)
    args = p.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    if args.candidate_roms:
        args.candidate_roms.mkdir(parents=True, exist_ok=True)
    runtime, symbols = compile_runtime(args.toolchain.resolve())
    editions = {}
    for edition, parent_sha in PUBLIC.items():
        name = f'Pokemon-Journey-Gen1-4-{edition}'
        public = (args.base / (name + '.gba')).read_bytes()
        if sha(public) != parent_sha:
            raise ValueError(f'Unexpected public base for {edition}')
        source = coast_candidate(public, edition)
        circuit, sites, size = transform(source, edition, runtime, symbols)
        rod, _, _ = build_good_rod(source)
        candidate = compose(source, circuit, rod)
        patch = bps(source, candidate)
        if apply(patch, source) != candidate:
            raise ValueError(f'Patch round trip failed for {edition}')
        artifact = name + '-third-rival.bps'
        (args.out / artifact).write_bytes(patch)
        if args.candidate_roms:
            (args.candidate_roms / (name + '.gba')).write_bytes(candidate)
        editions[edition] = dict(input_sha256=sha(source), output_sha256=sha(candidate),
                                 patch=artifact, patch_sha256=sha(patch),
                                 good_rod_sha256=sha(rod), circuit_only_sha256=sha(circuit))
    manifest = dict(editions=editions, sites=sites, code_offset=f'{PAYLOAD:x}', payload_size=size,
                    win_variable='0x4083', trainer_ids=[FIRST_TRAINER, FIRST_TRAINER + 15], teams=dict(HERO_TEAMS))
    (args.out / 'validation.json').write_text(json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__':
    main()
