"""Percorre os grupos de mapas das campanhas v12 e v13 da Gen 1–4."""
import struct

TABLE = 0x1516C90
ORIGINAL_96 = 0x1516AD0
ORIGINAL_97 = 0x1516AE8


def pointer(data, offset):
    value = struct.unpack_from("<I", data, offset)[0] - 0x08000000
    if not 0 < value < len(data):
        raise ValueError(f"Ponteiro de mapa inválido em {offset:#x}")
    return value


def map_headers(data):
    starts = [pointer(data, TABLE + i * 4) for i in range(100)]
    ends = starts[1:] + [TABLE]
    # O #233 preserva os seis endereços antigos, copia a tabela para a
    # reserva da praia e acrescenta 96.6. O grupo 95 termina no endereço antigo.
    start = starts[96]
    if starts[97] != ORIGINAL_97:
        raise ValueError("Conferir o limite do grupo 97")
    if start != ORIGINAL_96:
        if data[start:start + 24] != data[ORIGINAL_96:ORIGINAL_97]:
            raise ValueError("Os seis mapas anteriores do grupo 96 mudaram")
        beach = pointer(data, start + 24)
        if struct.unpack_from("<H", data, beach + 18)[0] != 1833:
            raise ValueError("Layout inesperado para a praia 96.6")
        ends[95], ends[96] = ORIGINAL_96, start + 28
        if 0x9E8700 <= start < 0x9E8B00:
            # A foz acrescenta duas salas após a praia, sem renumerar as antigas.
            for n in (7, 8):
                head = pointer(data, start + n * 4)
                if struct.unpack_from("<H", data, head + 18)[0] != 1827 + n:
                    raise ValueError(f"Layout inesperado para a foz 96.{n}")
            ends[96] = start + 36
    for group, (first, end) in enumerate(zip(starts, ends, strict=True)):
        if (end - first) % 4 or not 0 < end - first <= 256 * 4:
            raise ValueError(f"Faixa de mapas inválida no grupo {group}")
        for number, offset in enumerate(range(first, end, 4)):
            yield group, number, pointer(data, offset)
