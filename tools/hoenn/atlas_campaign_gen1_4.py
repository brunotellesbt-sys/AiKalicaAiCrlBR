"""Combine the two approved Gen 1–4 campaigns with the field data of PR #158."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / 'mods/hoenn/atlas-campaign-gen1-4'
from verify_atlas_route_pruning import apply
from prepare_gen1_4_postgame_repairs import LAYOUTS
from verify_atlas_approved_routes import DIRECTORY, DOWNLOADS, check_terrain, LAYOUTS as CUT_MAPS

PAYLOAD_SHA = '2329df52511e664edb5f67eb2eabd62034364185bb0dac7443c2527bee258548'
BASE = 0x08000000
CODE, BACKGROUND, MOVES, TILES = 0x1fe3900, 0x1fe8100, 0x1ff2000, 0x1ff7000
# The same chart is compiled into the world map and the Pokédex.
ART = {'sWorldPalette': (0x9048b4, 0x9187f8), 'sWorldTilemap': (0x915cb8, 0x9ea918),
       'sWorldDetailPixels': (0x9098b4, 0x9dabe8)}
# At all four LoadBgTiles call sites the size is loaded in r2 in units of 64 bytes.
TILE_LOADS = [(0x179fc4, 0x17a0b4, 0x9164b8), (0x17a2ec, 0x17a48c, 0x9164b8),
              (0x17a75e, 0x17aa40, 0x9eb118), (0x17abfa, 0x17ae10, 0x9eb118)]


def digest(data):
    return sha256(data).hexdigest()


def manifest(path):
    return json.loads(path.read_bytes())


def checked(data, expected, label):
    if digest(data) != expected:
        raise ValueError(f'SHA-256 divergente em {label}')
    return data


def pointer(rom, at):
    return struct.unpack_from('<I', rom, at)[0] - BASE


def map_block(rom, map_id):
    groups = LAYOUTS['avatar-coast'].map_groups
    group = pointer(rom, groups + 4 * (map_id >> 8))
    header = pointer(rom, group + 4 * (map_id & 255))
    return pointer(rom, pointer(rom, header) + 12)


def build(campaign, approved, edition):
    name = f'Pokemon-Journey-Gen1-4-{edition}.gba'
    joint = manifest(HERE.parent / 'gen1-4-joint/validation.json')
    checked(campaign, joint['editions'][edition]['rom_sha256'], name + ' #155')
    atlas = manifest(DIRECTORY / 'validation.json')
    checked(approved, atlas['editions'][name]['rom_sha256'], name + ' #158')
    blocks = {}
    for key, ref in atlas['builds']['4']['blocks'].items():
        at, size = ref['offset'], ref['size']
        blocks[key] = checked(approved[at:at + size], ref['sha256'], key)
    check_terrain(blocks, campaign)
    rom = bytearray(campaign)

    def replace(at, old, new):
        if len(old) != len(new) or rom[at:at + len(old)] != old:
            raise ValueError(f'Intervalo ocupado ou incompatível em {at:#x}')
        rom[at:at + len(new)] = new

    for key, packed_map in manifest(HERE / 'layouts.json').items():
        at = map_block(campaign, packed_map)
        data = blocks[key]
        if packed_map in CUT_MAPS:
            rom[at:at + len(data)] = data
        elif rom[at:at + len(data)] != data:
            raise ValueError(f'Historical coastline differs in {key}')
    # check_terrain authenticates the old AREA table except for the five moved rows.
    at = 0x90495c
    data = blocks['sWorldDexLocations']
    rom[at:at + len(data)] = data
    for key, offsets in ART.items():
        for at in offsets:
            rom[at:at + len(blocks[key])] = blocks[key]
    payload = checked((HERE / 'migration.bin').read_bytes(), PAYLOAD_SHA, 'migration.bin')
    for at, data in ((CODE, payload), (BACKGROUND, blocks['sAtlasBackground']),
                     (MOVES, blocks['sJourneyPrunedRouteMoves']), (TILES, blocks['sWorldTiles'])):
        replace(at, b'\xff' * len(data), data)
    for at, literal, old in TILE_LOADS:
        replace(at, struct.pack('<H', 0x228c), struct.pack('<H', 0x2200 + len(blocks['sWorldTiles']) // 64))
        replace(literal, struct.pack('<I', BASE + old), struct.pack('<I', BASE + TILES))
    # Tail calls preserve the original ABI and the callers' return address.
    for at, prologue, target in [(0x188d00, 'f0b5de4657464e46', 0x1fe397c),
                                 (0x1a471c, 'f0b58c4607000123', 0x1fe42e8)]:
        replace(at, bytes.fromhex(prologue), struct.pack('<HHI', 0x4b00, 0x4718, BASE + target + 1))
    return bytes(rom)


LAYER = HERE.name


def campaigns(games):
    """Reapply the four verified campaign layers from their common Frontier parent."""
    result = {}
    for edition in ('Normal', 'Hard'):
        name = f'Pokemon-Journey-Gen1-4-{edition}.gba'
        rom = (games / name).read_bytes()
        for layer in ('frontier-dex-habitats', 'persistent-avatar', 'avatar-coast-campaign', 'gen1-4-joint'):
            folder = HERE.parent / layer
            row = manifest(folder / 'validation.json')['editions'][edition]
            checked(rom, row['parent_sha256'], f'{edition} base {layer}')
            patch = checked((folder / (edition + '.bps')).read_bytes(), row['patch_sha256'], layer)
            rom = checked(apply(patch, rom), row['rom_sha256'], edition + ' ' + layer)
        result[edition] = rom
    return result


def stage(games, profiles, cartridges):
    expected = manifest(HERE / 'validation.json')['editions']
    result = profiles.copy()
    for edition, campaign in cartridges.items():
        name = f'Pokemon-Journey-Gen1-4-{edition}.gba'
        approved = checked((games / name).read_bytes(), profiles[name]['rom_sha256'], name)
        rom = checked(build(campaign, approved, edition), expected[edition]['rom_sha256'], name)
        (games / name).write_bytes(rom)
        result[name] = {**profiles[name], 'rom_sha256': digest(rom)}
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('edition', choices=('Normal', 'Hard'))
    parser.add_argument('campaign', type=Path, help='GBA da edição no #155')
    parser.add_argument('output', type=Path, help='novo arquivo .gba')
    args = parser.parse_args()
    approved = DOWNLOADS / f'Pokemon-Journey-Gen1-4-{args.edition}.gba'
    rom = build(args.campaign.read_bytes(), approved.read_bytes(), args.edition)
    with args.output.open('xb') as out:
        out.write(rom)
    print(digest(rom), args.output)
