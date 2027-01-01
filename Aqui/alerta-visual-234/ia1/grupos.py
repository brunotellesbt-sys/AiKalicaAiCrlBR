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
        # O protótipo da IA 3 tinha só 96.7. A versão publicada tem também 96.8.
        if start in (0x4E6420, 0x4E6500, 0x38F4AC, 0x51E080, 0x153F000) or 0x9E8700 <= start < 0x9E8B00:
            count = {0x4E6420: 8, 0x4E6500: 11, 0x38F4AC: 12, 0x51E080: 13, 0x153F000: 95}.get(start, 9)
            # O 14º slot da tabela estendida ficou zerado até a loja de Pallet.
            if start == 0x51E080 and any(data[start + 52:start + 56]):
                count = 14
            # A loja de Ever Grande ocupa o próximo slot livre da tabela das casas.
            if start == 0x153F000 and any(data[start + 380:start + 384]):
                count = 96
                if any(data[start + 384:start + 388]):
                    count = 98  # terceiro andar e cobertura de Ever Grande
                    if any(data[start + 392:start + 396]):
                        count = 108  # continuação de Circuit Town e nove interiores
                        if any(data[start + 432:start + 436]):
                            count = 110  # sala e quarto no terceiro andar
                            if any(data[start + 440:start + 448]):
                                count = 112  # sala e quarto de Cinnabar
                                if any(data[start + 448:start + 464]):
                                    count = 116  # residência de Blaine
            layouts = pointer(data, 0x9B5EC)
            for n in range(7, min(14, count)):
                head = pointer(data, start + n * 4)
                layout = {10: 870, 11: 871, 12: 1837, 13: 450}.get(n, 1827 + n)
                if (struct.unpack_from("<H", data, head + 18)[0] != layout
                        or pointer(data, head) != pointer(data, layouts + 4 * (layout - 1))):
                    raise ValueError(f"Layout inesperado para o mapa 96.{n}")
            ends[96] = start + 4 * count
    for group, (first, end) in enumerate(zip(starts, ends, strict=True)):
        if (end - first) % 4 or not 0 < end - first <= 256 * 4:
            raise ValueError(f"Faixa de mapas inválida no grupo {group}")
        for number, offset in enumerate(range(first, end, 4)):
            yield group, number, pointer(data, offset)
