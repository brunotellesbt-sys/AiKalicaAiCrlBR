"""Pescadores de praia com equipes nativas e vitórias independentes."""

from struct import pack, pack_into, unpack_from
from mapa import pointer
from terreno import grid
from nadadores import BANK, FIRST, DIRECTIONS, encode
from build_gen1_4_good_rod import address, half

FLAG = 0x1058
SITES = [
    (
        (90, 39),
        10,
        21,
        3,
        336,
        "Reed",
        "My line just went slack.\nTime for a battle!",
        "You hooked me!",
        "Small fish hide in the shade\nof these cliffs.",
    ),
    (
        (90, 42),
        25,
        16,
        0,
        337,
        "Gus",
        "I cast at sunrise.\nWhat time do you fish?",
        "What a catch!",
        "Try casting just beyond\nthe white foam.",
    ),
    (
        (91, 86),
        6,
        14,
        0,
        338,
        "Cole",
        "Feel that tug?\nSomething big is out there!",
        "Too strong for my line!",
        "I let the little ones go.\nThey have growing to do.",
    ),
    (
        (92, 76),
        27,
        15,
        1,
        343,
        "Otis",
        "The tide is out.\nShall we battle?",
        "You turned the tide!",
        "At high tide the fish\nswim right up to us.",
    ),
    (
        (93, 87),
        13,
        13,
        3,
        345,
        "Len",
        "I found this quiet spot\nby following the gulls.",
        "That was a splash!",
        "Watch where the gulls dive.\nThe fish are close by.",
    ),
    (
        (95, 27),
        8,
        20,
        1,
        668,
        "Dale",
        "My partner stole my bait!\nWant to meet him?",
        "He needs a snack!",
        "I always pack extra bait\nfor my hungry team.",
    ),
]


def install(game, out):
    # O intervalo 1060..10FF já está completo. Reutilizar a tabela
    # de exceções, sem deslocar os IDs ou flags dos treinadores antigos.
    flags = list(unpack_from("<9H", out, 0x49CF14))
    for tid in range(1760, 1967):
        flags.append(tid + (0x920 if tid <= 1800 else 0x500 if tid < 1807 else 0x951))
    flags.extend(range(FLAG, FLAG + len(SITES)))
    cursor = 0x11DDA00
    if any(out[cursor:0x11DEE00]):
        raise ValueError("Reserva da pesca")

    def add(block):
        nonlocal cursor
        p = cursor
        cursor += (len(block) + 3) & ~3
        if cursor > 0x11DEE00:
            raise ValueError("Limite dos eventos de pesca")
        out[p : p + len(block)] = block
        return address(p)

    refs = add(half(*flags))
    for p in (
        0xB6138,
        0xB620C,
        0xB6390,
        0xB76F4,
        0xB77DC,
        0xB784C,
        0xB78BC,
        0xB792C,
        0xB8020,
        0xB80D0,
        0xB85C8,
        0xB8698,
        0xB8864,
    ):
        if out[p : p + 4] != address(0x49CF14):
            raise ValueError(hex(p))
        out[p : p + 4] = refs
    for p in (
        0xB60BC,
        0xB616A,
        0xB61BE,
        0xB62BC,
        0xB76AA,
        0xB7782,
        0xB7806,
        0xB7876,
        0xB78E6,
        0xB7FBE,
        0xB8068,
        0xB855E,
        0xB863C,
        0xB8796,
        0xB87DC,
    ):
        if out[p] != 8 or not 0x28 <= out[p + 1] <= 0x2F:
            raise ValueError(hex(p))
        out[p] = len(flags) - 1
    if out[0x11D8404:0x11D8406] != half(0x2940):
        raise ValueError("Seletor da campanha")
    out[0x11D8404] += len(SITES)
    for p in (
        0x7D0C,
        0x13FB0,
        0x17ACC,
        0x57DCC,
        0x58540,
        0x8614C,
        0x8708C,
        0x879C4,
        0x87D9C,
        0x8CB98,
        0xA42C8,
        0xB7190,
        0xB7C44,
        0xBFE88,
        0x108F40,
        0x15AE54,
        0x171200,
        0x171C64,
        0x1732AC,
        0x179398,
        0x179450,
        0x19126C,
        0x1C9CF8,
        0x1CA464,
        0x1CB818,
        0x1F0448,
        0x1F0520,
        0x1F1E64,
        0x20B368,
    ):
        if unpack_from("<I", out, p)[0] != 1966:
            raise ValueError(hex(p))
        pack_into("<I", out, p, 1966 + len(SITES))

    for i, (k, x, y, facing, team, name, *lines) in enumerate(SITES):
        cells = grid(game, k)
        dx, dy = DIRECTIONS[facing]
        if any(cells[x + dx * d, y + dy * d] != 0x3115 for d in range(4)):
            raise ValueError((k, x, y))
        start = BANK + (64 + i) * 52
        if any(out[start : start + 52]) or start + 52 > 0x122B200:
            raise ValueError(name)
        src = 0x4DBC78 + 52 * (FIRST + team)
        out[start : start + 52] = out[src : src + 52]
        out[start + 34 : start + 46] = encode(name).ljust(12, b"\0")
        script = bytearray(out[0x3F50F3 : 0x3F50F3 + 50])
        pack_into("<H", script, 3, 1967 + i)
        for offset, text in zip((5, 9, 43), lines, strict=True):
            script[offset : offset + 4] = add(encode(text))
        slot = game.headers[k] + 4
        h = pointer(out, slot)
        header = bytearray(out[h : h + 20])
        objects = bytearray()
        if header[0]:
            obj = pointer(out, h + 4)
            objects += out[obj : obj + 24 * header[0]]
        local = min(set(range(1, 255)) - set(objects[::24]))
        objects += (
            pack("<BHBhhBBBxHH", local, 50, 0, x, y, 3, 7 + facing, 0, 1, 3)
            + add(script)
            + bytes(4)
        )
        header[0] += 1
        header[4:8] = add(objects)
        out[slot : slot + 4] = add(header)
