#!/usr/bin/env python3
"""Build the gym gates for the proven Gen 1–4 third-rival circuit."""

import argparse
import json
from pathlib import Path
import struct
import subprocess
import tempfile

from build_gen1_4_good_rod import (
    BASE, EventScripts, RESULT, address, apply, bps, map_header, pointer, sha,
)
from build_gen1_4_third_rival import GCC_FLAGS

ROOT = Path(__file__).resolve().parents[2]
PARENT_MANIFEST = ROOT / 'mods/hoenn/gen1-4-third-rival/validation.json'
FOUR_ISLAND_MANIFEST = ROOT / 'mods/hoenn/gen1-4-four-island/validation.json'
PAYLOAD = 0x4EB000
DOOR_HOOK = 0x172F18
STAIR_TEST_CALL = 0x137368
TRAINER_COMMAND = 0x2926C8
GYMS = (
    ('RustboroCity_Gym', 'RustboroCity', 0x0B03, 0x0003, 0xFFFF, 265, (27, 19)),
    ('DewfordTown_Gym', 'DewfordTown', 0x0303, 0x000B, 0xFFFF, 266, (8, 17)),
    ('MauvilleCity_Gym', 'MauvilleCity', 0x0A00, 0x0002, 0xFFFF, 267, (8, 5)),
    ('LavaridgeTown_Gym_1F', 'LavaridgeTown', 0x0401, 0x000C, 0x0402, 268, (5, 15)),
    ('PetalburgCity_Gym', 'PetalburgCity', 0x0801, 0x0000, 0xFFFF, 269, (15, 8)),
    ('FortreeCity_Gym', 'FortreeCity', 0x0C01, 0x0004, 0xFFFF, 270, (22, 11)),
    ('MossdeepCity_Gym', 'MossdeepCity', 0x0E00, 0x0006, 0xFFFF, 271, (38, 9)),
    ('SootopolisCity_Gym_1F', 'SootopolisCity', 0x0F00, 0x0007, 0x0F01, 272, (31, 32)),
    ('PewterCity_Gym_Frlg', 'PewterCity_Frlg', 0x2802, 0x2502, 0xFFFF, 1168, (15, 16)),
    ('CeruleanCity_Gym_Frlg', 'CeruleanCity_Frlg', 0x2905, 0x2503, 0xFFFF, 1169, (31, 21)),
    ('VermilionCity_Gym_Frlg', 'VermilionCity_Frlg', 0x2B06, 0x2505, 0xFFFF, 1170, (14, 25)),
    ('CeladonCity_Gym_Frlg', 'CeladonCity_Frlg', 0x2C10, 0x2506, 0xFFFF, 1171, (11, 30)),
    ('FuchsiaCity_Gym_Frlg', 'FuchsiaCity_Frlg', 0x2D03, 0x2507, 0xFFFF, 1172, (9, 32)),
    ('SaffronCity_Gym_Frlg', 'SaffronCity_Frlg', 0x3003, 0x250A, 0xFFFF, 1174, (46, 12)),
    ('CinnabarIsland_Gym_Frlg', 'CinnabarIsland_Frlg', 0x2E00, 0x2508, 0xFFFF, 1173, (20, 4)),
    ('ViridianCity_Gym_Frlg', 'ViridianCity_Frlg', 0x2701, 0x2501, 0xFFFF, 1550, (36, 10)),
    ('JourneyLavenderGym', 'LavenderTown_Frlg', 0x5700, 0x2504, 0xFFFF, 1760, (27, 13)),
    ('JourneyLilycoveGym', 'LilycoveCity', 0x5701, 0x0005, 0xFFFF, 1761, (47, 25)),
    ('JourneyEverGrandeGym', 'EverGrandeCity', 0x5702, 0x0008, 0xFFFF, 1762, (11, 54)),
    ('JourneyFallarborGym', 'FallarborTown', 0x5703, 0x000D, 0xFFFF, 1763, (14, 22)),
    ('JourneySlateportGym', 'SlateportCity', 0x5704, 0x0001, 0xFFFF, 1764, (13, 21)),
    ('JourneySixIslandGym', 'SixIsland_Frlg', 0x5705, 0x2512, 0xFFFF, 1765, (5, 17)),
    ('JourneyThreeIslandGym', 'ThreeIsland_Frlg', 0x5706, 0x250E, 0xFFFF, 1766, (4, 18)),
    ('JourneyOakBasementGym', 'PalletTown_ProfessorOaksLab_Frlg',
     0x5707, 0x2603, 0xFFFF, 1767, (11, 6)),
)


def compile_runtime(toolchain):
    with tempfile.TemporaryDirectory(prefix='circuit-gates-') as temp:
        folder = Path(temp)
        lines = ['static const struct Gym sGyms[] = {']
        for badge, (_, _, room, city, floor, leader, (x, y)) in enumerate(GYMS):
            kanto = int(city >> 8 >= 0x25)
            lines.append(f'    {{{city:#x}, {room:#x}, {floor:#x}, {leader}, {x}, {y}, {badge}, {kanto}}},')
        (folder / 'gym_doors.inc').write_text('\n'.join([*lines, '};', '']))
        elf, binary = folder / 'gates.elf', folder / 'gates.bin'
        subprocess.run(
            [toolchain / 'arm-none-eabi-gcc', f'-B{toolchain}/', *GCC_FLAGS,
             f'-I{folder}', '-Wl,--build-id=none', '-Wl,-e,CircuitGymDoor',
             f'-Wl,-Ttext={BASE + PAYLOAD:#x}', Path(__file__).with_name('third_rival_gates.c'),
             '-o', elf],
            check=True,
        )
        subprocess.run([toolchain / 'arm-none-eabi-objcopy', '-O', 'binary',
                        '-j', '.text', '-j', '.rodata', elf, binary], check=True)
        symbols = {}
        for line in subprocess.check_output([toolchain / 'arm-none-eabi-nm', elf], text=True).splitlines():
            value, kind, name = line.split()
            if kind == 'T':
                symbols[name] = int(value, 16) - BASE
        return binary.read_bytes(), symbols


def field_scripts(start):
    s = EventScripts(start)
    s.label('warning')
    s.raw('69')  # lockall
    for index in range(1, 5):
        s.eq(RESULT, index, f'port_{index}')
    s.jump('05', 'finish')
    for index in range(1, 5):
        s.label(f'port_{index}')
        s.message('wins')
        s.message(f'where_{index}')
        s.jump('05', 'finish')
    s.label('finish')
    s.raw('6b 02')  # releaseall, end

    s.label('wins')
    s.raw('d1 dd e2 00 fd 02 00')  # "Win {STR_VAR_1} "
    s.text('wins_body', 'more against the rival\nbefore your next BADGE.')
    s.text('where_1', 'Take a WORLD PORTS ferry.\nTry the VERMILION pier.')
    s.text('where_2', 'Take a WORLD PORTS ferry.\nTry SLATEPORT town pier.')
    s.text('where_3', 'Take a WORLD PORTS ferry.\nTry ONE ISLAND pier.')
    s.text('where_4', 'Take a WORLD PORTS ferry.\nTry LAVENDER PORT.')
    return s


def check_doors(source):
    for room_name, _, room, city, _, _, point in GYMS:
        events = pointer(source, map_header(source, city) + 4)
        warps = pointer(source, events + 8)
        records = [struct.unpack_from('<hhBBBB', source, warps + 8 * i)
                   for i in range(source[events + 1])]
        if not any((x, y) == point and (group << 8) | number == room
                   for x, y, _, _, number, group in records):
            raise ValueError(f'Door no longer leads to {room_name}')


def thumb_bl(site, target):
    halfwords = (target - (site + 4)) // 2
    if not -(1 << 21) <= halfwords < (1 << 21):
        raise ValueError('Thumb call is out of range')
    return struct.pack('<HH', 0xF000 | ((halfwords >> 11) & 0x7FF),
                       0xF800 | (halfwords & 0x7FF))


def build_rom(source, runtime, symbols):
    check_doors(source)
    if source[DOOR_HOOK:DOOR_HOOK + 8].hex() != 'f0b5ce4647460b04':
        raise ValueError('Unexpected native door entry')
    if source[STAIR_TEST_CALL:STAIR_TEST_CALL + 4] != thumb_bl(STAIR_TEST_CALL, 0x1457B4):
        raise ValueError('Unexpected native directional stair test')
    if source[TRAINER_COMMAND:TRAINER_COMMAND + 4].hex() != '19a8200a':
        raise ValueError('Unexpected native trainerbattle opcode')

    payload = bytearray(runtime)
    target = bytearray(source)
    scripts = field_scripts(PAYLOAD + len(payload))
    payload.extend(scripts.resolve())
    while len(payload) % 4:
        payload.append(0)
    start = symbols['GateScriptTable'] - PAYLOAD
    payload[start:start + 4] = address(scripts.labels['warning'])
    if source[PAYLOAD:PAYLOAD + len(payload)] != bytes(len(payload)):
        raise ValueError('Gym gate payload would overlap existing ROM content')
    target[PAYLOAD:PAYLOAD + len(payload)] = payload
    target[DOOR_HOOK:DOOR_HOOK + 8] = bytes.fromhex('004b1847') + address(symbols['CircuitGymDoor'] | 1)
    target[STAIR_TEST_CALL:STAIR_TEST_CALL + 4] = thumb_bl(STAIR_TEST_CALL, symbols['CircuitStairWarp'])
    target[TRAINER_COMMAND:TRAINER_COMMAND + 4] = address(symbols['CircuitGymTrainer'] | 1)
    return bytes(target), len(payload)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', required=True, type=Path, help='Directory with the two PR #174 candidates, optionally with the #175 repair')
    parser.add_argument('--toolchain', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--candidate-roms', type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    if args.candidate_roms:
        args.candidate_roms.mkdir(parents=True, exist_ok=True)

    current = json.loads(PARENT_MANIFEST.read_text())['editions']
    four_island = json.loads(FOUR_ISLAND_MANIFEST.read_text())
    runtime, symbols = compile_runtime(args.toolchain.resolve())
    report = {}
    for edition, data in current.items():
        name = f'Pokemon-Journey-Gen1-4-{edition}'
        source = (args.base / f'{name}.gba').read_bytes()
        input_hash = sha(source)
        repaired = four_island[edition]['rivais']
        if repaired['parent_sha256'] != data['output_sha256']:
            raise ValueError(f'Inconsistent #174/#175 manifests for {edition}')
        parent = {data['output_sha256']: '#174', repaired['rom_sha256']: '#174 + #175'}.get(input_hash)
        if parent is None:
            raise ValueError(f'Unexpected Gen 1–4 #174 or #175 base for {edition}')
        candidate, size = build_rom(source, runtime, symbols)
        filename = name + '-gym-gates.bps'
        patch = bps(source, candidate)
        if apply(patch, source) != candidate:
            raise ValueError(f'BPS round trip failed for {edition}')
        (args.out / filename).write_bytes(patch)
        if args.candidate_roms:
            (args.candidate_roms / (name + '.gba')).write_bytes(candidate)
        report[edition] = dict(parent=parent, input_sha256=input_hash, output_sha256=sha(candidate),
                               patch=filename, patch_sha256=sha(patch))
    details = dict(editions=report, gyms=[dict(room=room, city=city, room_id=room_id, city_id=city_id,
                   badge=index, leader=leader, entrance=point)
                   for index, (room, city, room_id, city_id, _, leader, point) in enumerate(GYMS)],
                   thresholds=[7, 11, 15, 18], payload_offset=hex(PAYLOAD), payload_size=size)
    (args.out / 'validation.json').write_text(json.dumps(details, indent=2) + '\n')


if __name__ == '__main__':
    main()
