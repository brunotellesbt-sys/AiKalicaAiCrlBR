"""Decodificar bancos .fastSmol e .smol da campanha, sem executar a ROM."""

from struct import unpack_from


def table(data, start):
    words = unpack_from("<3I", data, start)
    frequencies = [(v >> shift) & 63 for v in words for shift in range(0, 30, 6)]
    frequencies.append(sum((v >> 30) << (2 * i) for i, v in enumerate(words)))
    if sum(frequencies) != 64:
        raise ValueError("Frequências Smol inválidas")
    result = []
    for symbol, count in enumerate(frequencies):
        for n in range(count, 2 * count):
            width = 7 - n.bit_length()
            result.append((symbol, width, (n << width) - 64))
    return result


def decode(data, start):
    first, second = unpack_from("<II", data, start)
    mode = first & 15
    size = ((first >> 4) & 16383) * 4
    count = (first >> 18) * 2
    state, words, length = second & 63, (second >> 6) & 8191, second >> 19
    if size % 32 or not 0 < size <= 32768 or not count or not length:
        raise ValueError("Tamanho Smol inválido")
    start += 8
    if mode == 1:
        symbols = data[start : start + count]
        commands = data[start + count : start + count + length]
    elif mode in (5, 6):
        # Duas tabelas tANS compartilham o estado de 6 bits e o fluxo de bits.
        if start + 24 + 4 * words > len(data):
            raise ValueError("Fluxo tANS truncado")
        bits = int.from_bytes(data[start + 24 : start + 24 + 4 * words], "little")
        used = 0

        def expand(entries, total, delta):
            nonlocal state, bits, used
            out = bytearray(total)
            current = 0
            for i in range(total * 2):
                value, width, base = entries[state]
                current = (current + value) & 15 if delta else value
                out[i // 2] |= current << (4 * (i % 2))
                # O último símbolo encerra a sequência sem precisar do próximo estado.
                if used > 32 * words:
                    raise ValueError("Fluxo tANS truncado")
                state = base + (bits & ((1 << width) - 1))
                bits >>= width
                used += width
            return out

        commands = expand(table(data, start), length, False)
        symbols = expand(table(data, start + 12), count, mode == 6)
    else:
        raise ValueError(f"Modo Smol não suportado {mode}")

    cursor = pos = 0
    out = bytearray()

    def number():
        nonlocal cursor
        if cursor >= len(commands):
            raise ValueError("Sequência Smol incompleta")
        first = commands[cursor]
        cursor += 1
        if first < 128:
            return first
        if cursor >= len(commands):
            raise ValueError("Número Smol truncado")
        cursor += 1
        return (first & 127) | commands[cursor - 1] << 7

    while cursor < length:
        copies, distance = number(), number()
        end = pos + (2 if copies else 2 * distance)
        if end > len(symbols) or not distance or len(out) + end - pos + 2 * copies > size:
            raise ValueError("Comprimento Smol inválido")
        out.extend(symbols[pos:end])
        pos = end
        if copies and distance * 2 > len(out):
            raise ValueError("Referência Smol fora do banco")
        for _ in range(2 * copies):
            out.append(out[-2 * distance])
    if len(out) != size or pos != count:
        raise ValueError("Tamanho final Smol divergente")
    return bytes(out)
