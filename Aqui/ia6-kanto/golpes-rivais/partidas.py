"""Shared readers for the native #221 trainer and party layouts."""
import struct
from hashlib import sha256


def digest(data):
    return sha256(data).hexdigest()


def party(data):
    assert len(data) and len(data) % 100 == 0
    return [member(data[i:i+100]) for i in range(0, len(data), 100)]


def member(raw):
    pid, owner = struct.unpack_from('<II', raw)
    key = pid ^ owner
    plain = struct.pack('<12I', *(v ^ key for v in struct.unpack_from('<12I', raw, 32)))
    checksum, = struct.unpack_from('<H', raw, 28)
    if sum(struct.unpack('<24H', plain)) & 65535 != checksum:
        plain = raw[32:80]
        assert sum(struct.unpack('<24H', plain)) & 65535 == checksum
    growth = 12 * int('000000112323112323112323'[pid % 24])
    moves = 12 * int('112323000000231132231132'[pid % 24])
    sid, = struct.unpack_from('<H', plain, growth)
    actions = struct.unpack_from('<4H4B', plain, moves)
    # Ignore only the move/PP block and its dependent checksum. Include IVs,
    # nature, species, item, EVs, actual level, HP, stats and personality.
    other = raw[:28] + raw[30:32] + plain[:moves] + plain[moves+12:] + raw[80:]
    return (sid & 2047, raw[84], list(actions[:4]), list(actions[4:]), digest(other))


def initial(rom, sid, level):
    """Mirror the existing level-up queue independently of the rival selector."""
    pointer, = struct.unpack_from('<I', rom, 0xAAF110 + sid*260 + 148)
    assert 0x08000000 <= pointer < 0x09FFFFFF
    pos = pointer - 0x08000000
    result = []
    for i in range(256):
        move, start = struct.unpack_from('<HH', rom, pos + 4*i)
        if move == 65535 or start > level:
            break
        if start and move not in result:
            result.append(move)
            result = result[-4:]
    else:
        raise ValueError((sid, level))
    return result + [0]*(4-len(result))


def pp(rom, move):
    return rom[0xA8CAAC + move*68 + 14]
