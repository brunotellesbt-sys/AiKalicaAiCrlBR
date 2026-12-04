"""Rebuild the six Red campaign batteries from the documented Gen 1–4 milestones."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[2]
CAMPAIGN = ROOT / 'Aqui/ia6-kanto'
REFERENCE = 'normal-frontier-qualificatoria.sav'
MILESTONES = (
    'normal-navio-19-recrutas.sav', 'normal-galactic-concluida.sav', 'normal-kanto-hof.sav',
    'normal-campeao-kanto-e-hoenn.sav', 'normal-creation-antes-de-arceus.sav', 'normal-creation-arceus.sav',
)
# Compiled save layout of the ROMs that wrote these specific batteries.
SECTOR = 4096
PAYLOAD = 3968
AVATAR_SECTOR = 3
AVATAR_OFFSET = 8600 + 2 * (0x405f - 0x4000) - (AVATAR_SECTOR - 1) * PAYLOAD
TRAINER_OFFSET = 19


def sections(data, slot):
    result = {}
    counters = set()
    for sector in range(slot * 15, (slot + 1) * 15):
        start = sector * SECTOR
        key, checksum, signature, counter = struct.unpack_from('<HHII', data, start + SECTOR - 12)
        if signature != 0x08012025 or key in result:
            raise ValueError('Invalid or repeated campaign sector')
        result[key] = start
        counters.add(counter)
    if set(result) != set(range(15)) or len(counters) != 1:
        raise ValueError('Incomplete campaign save slot')
    return result


def checksum(data, start):
    words = struct.unpack_from(f'<{PAYLOAD // 4}I', data, start)
    total = sum(words) & 0xffffffff
    return (total + (total >> 16)) & 0xffff


def recover():
    known = {}
    for report in ('marco-final.json', 'marco-creation-cave.json'):
        for row in json.loads((CAMPAIGN / report).read_text())['retomadas']:
            known[row['arquivo']] = row['sha256']

    def original(name):
        data = (CAMPAIGN / 'saves' / name).read_bytes()
        if len(data) != 128 * 1024 or hashlib.sha256(data).hexdigest() != known[name]:
            raise ValueError(f'Unexpected source battery: {name}')
        return data

    before = original(REFERENCE)
    trainer = None
    for slot in range(2):
        sectors = sections(before, slot)
        start = sectors[0] + TRAINER_OFFSET
        current = before[start:start + 4]
        if trainer is not None and trainer != current:
            raise ValueError('Reference slots belong to different trainers')
        trainer = current
        if struct.unpack_from('<H', before, sectors[AVATAR_SECTOR] + AVATAR_OFFSET)[0] != 1:
            raise ValueError('Reference does not record Red in both slots')

    for name in MILESTONES:
        data = bytearray(original(name))
        if name == MILESTONES[0] and data[:15 * SECTOR] != before[:15 * SECTOR]:
            raise ValueError('Ship backup slot does not match the qualifying save')
        for slot in range(2):
            sectors = sections(data, slot)
            start = sectors[0] + TRAINER_OFFSET
            if data[start:start + 4] != trainer:
                raise ValueError(f'Unexpected trainer in {name}')
            base = sectors[AVATAR_SECTOR]
            field = base + AVATAR_OFFSET
            check = base + SECTOR - 10
            if struct.unpack_from('<H', data, check)[0] != checksum(data, base):
                raise ValueError(f'Invalid checksum in {name}')
            choice, = struct.unpack_from('<H', data, field)
            if choice not in (1, 3):
                raise ValueError(f'Unexpected choice in {name}')
            struct.pack_into('<H', data, field, 1)
            struct.pack_into('<H', data, check, checksum(data, base))
        yield name, bytes(data)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    target = parser.parse_args().output
    target.mkdir(parents=True, exist_ok=True)
    for name, data in recover():
        dest = target / name
        if dest.exists():
            if dest.read_bytes() != data:
                raise FileExistsError(dest)
        else:
            with dest.open('xb') as stream:
                stream.write(data)
