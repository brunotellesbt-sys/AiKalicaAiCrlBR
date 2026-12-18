"""Conectar Celadon à balsa nativa, sem substituir o bilhete ou as viagens existentes."""

from struct import pack
from build_gen1_4_good_rod import address, pointer

# Origem 13 é a antiga segunda parada de Slateport. Seu menu é idêntico
# ao da origem 1. Destinar a cópia ao novo porto e manter ambas na lista 1.
ORIGIN = 22
KANTO = 0x3E31E3 - 21 * 11
LISTS = 0x108A344
MENU = 0x3E2C6D


def install(source, setat, add, text):
    def ptr(at):
        return pointer(source, at)

    def jump(target):
        return b"\x05" + address(target)

    def case(value, target):
        return b"\x21\x00\x80" + pack("<H", value) + b"\x06\x01" + address(target)

    def option(i):
        return ptr(KANTO + 11 * i + 7)

    # Preservar o roteiro de Pallet, trocando apenas a origem e o destino
    # da nova linha. O próprio jogo verifica e entrega o World Ticket.
    origin = source[0x3E5121:0x3E512B]
    assert origin == b"\x16\x08\x80\x12\x00" + jump(0x3E22E6)
    captain = add(origin[:3] + pack("<H", ORIGIN) + origin[5:])
    arrival = bytearray(source[0x3E512B:0x3E5164])
    assert arrival[:5] == b"\x21\x08\x80\x12\x00"
    arrival[3:5] = pack("<H", ORIGIN)
    for at, old, new in [(23, 76, 96), (28, 41, 10)]:
        assert arrival[at : at + 2] == pack("<H", old)
        arrival[at : at + 2] = pack("<H", new)
    assert arrival[40:50] == b"\x16\x09\x80\x10\x00\x16\x0a\x80\x0d\x00"
    dest = add(arrival)
    # Cada cadeia de casos mantém o cancelamento de origens desconhecidas.
    # Para Hoenn e Sevii usamos as opções já oferecidas em Pallet.
    for last in (0x3E2D92, 0x3E31E3, 0x3E387B, 0x3E3CB6, 0x3E41AC):
        at = last + 11
        fallback = jump(0x3E24B4)
        menu = option(13) if last == 0x3E31E3 else ptr(last - 3 * 11 + 7)
        setat(at, fallback, jump(add(case(ORIGIN, menu) + fallback)))

    # Inserir CELADON PORT imediatamente antes de BACK. Reaproveitar as
    # listas idênticas, manter a ordem das escolhas e respeitar oito linhas.
    entry = address(text("CELADON PORT")) + bytes(4)
    back = address(0x451DAD) + bytes(4)
    actions = {}
    tails = {}
    for i in range(22):
        script = option(i)
        base = LISTS + 8 * i
        n = source[base + 4]
        assert source[script : script + 5] == bytes([0x6F, 0, 0, 0xC3 + i, 0])
        assert n in (6, 7)
        items = source[ptr(base) : ptr(base) + 8 * n]
        assert items.endswith(back)
        end = script + 10 + (n - 1) * 11
        assert source[end : end + 5] == jump(MENU)
        if i == 13:
            assert items == source[ptr(LISTS + 8) : ptr(LISTS + 8) + 8 * n]
            assert (
                source[script + 4 : end + 5]
                == source[option(1) + 4 : option(1) + end - script + 5]
            )
            setat(KANTO + 11 * i + 7, address(script), address(option(1)))
            continue
        if items not in actions:
            actions[items] = add(items[:-8] + entry + back)
        setat(
            base,
            address(ptr(base)) + pack("<I", n),
            address(actions[items]) + pack("<I", n + 1),
        )
        if n not in tails:
            tails[n] = add(case(n - 1, dest) + jump(MENU))
        setat(end, jump(MENU), jump(tails[n]))
    return captain
