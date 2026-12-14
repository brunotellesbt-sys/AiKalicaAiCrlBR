"""Cold-boot fixtures from the two Gen 1–4 Silph builds, independent of roms/."""
from hashlib import sha256
from pathlib import Path
from struct import unpack_from

from recover_ia6_avatar_saves import PAYLOAD, sections, checksum

ROOT = Path(__file__).resolve().parents[2]
PROOFS = ROOT / 'Aqui/provas-gen1-4/ia3/water-path/provas.zip'
ARCHIVE_HASH = '3057bbc7b669d369baa12c1f3484c94279a3190d07b05bdff80fbf7d06e4c5d7'
EDITIONS = ('Normal', 'Hard')
# Start, position at the intermediate save, actual (broken #245) avatar.
CASES = {
    'pe-7': ((15, 7), (17, 8), 1),
    'pe-9': ((15, 9), (17, 8), 1),
    'pe-20': ((18, 20), (20, 19), 1),
    'mar-8': ((15, 7), (17, 8), 8),
    'mar-19': ((18, 20), (20, 19), 8),
    'terra-7': ((15, 7), (15, 7), 8),
    'terra-9': ((15, 7), (15, 9), 8),
    'terra-18': ((18, 20), (18, 18), 8),
    'terra-20': ((18, 20), (18, 20), 8),
}
WATER = {(17, 8), (20, 19)}
FLAGS = slice(0x1e30, 0x2198)


def digest(data):
    return sha256(data).hexdigest()


def slots(data):
    """Both 15-sector slots, oldest first. These batteries never wrap the counter."""
    if len(data) != 131072:
        raise ValueError('Wrong battery size')
    entries = []
    for i in (0, 1):
        offsets = sections(data, i)
        for offset in offsets.values():
            if checksum(data, offset) != unpack_from('<H', data, offset + 4086)[0]:
                raise ValueError('Damaged sector')
        sequence = unpack_from('<I', data, offsets[0] + 4092)[0]
        payload = b''.join(data[offsets[n]:offsets[n] + PAYLOAD] for n in range(15))
        entries.append((sequence, payload))
    older, current = sorted(entries)
    if current[0] != older[0] + 1:
        raise ValueError('Nonconsecutive SAVE slots')
    return older, current


def check_avatar(block, xy, mode, height):
    # SAVE position and the persisted player object must agree on the same tile.
    if unpack_from('<HHBB', block) != (*xy, 37, 56):
        raise ValueError('Wrong Water Path position')
    if unpack_from('<HH', block, 0x1600) != (xy[0] + 7, xy[1] + 7):
        raise ValueError('Wrong object coordinates')
    if block[0x15f5] != {1: 243, 8: 245}[mode] or block[0x15fb] & 15 != height:
        raise ValueError('Wrong Red sprite or elevation')
