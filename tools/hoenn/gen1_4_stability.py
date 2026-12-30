"""Check the live Gen 1–4 downloads, including changes made after the original fixes."""

from pathlib import Path
from struct import unpack_from

ROM = 0x08000000
FIRST_EXTRA = 1903
RECORD_SIZE = 52
MON_SIZE = 36
NORMAL_BANK = 0x4DBC78 + FIRST_EXTRA * RECORD_SIZE
EXTRA_BANK = 0x122A394
# A grade da Rota 90, os gráficos dos ginásios e as cenas dos lendários usam a área
# das antigas falas. Ela nunca pode servir como equipe de um treinador.
MAP_DATA = (0x122BE00, 0x1269000)


def word(data, offset):
    return unpack_from("<I", data, offset)[0]


def check_code(data, offset, expected, routine):
    code = bytes.fromhex(expected)
    if data[offset:offset + len(code)] != code:
        raise ValueError(f"{routine} em {offset:#x} mudou. Conferir a reserva de memória.")


def check_atlas(data):
    # O estado e o zoom têm buffers fixos fora de gHeap. As duas chamadas
    # devem usar os pontos de entrada do mesmo inicializador do #290.
    check_code(data, 0x17B1C8, "6bf3c2fe", "Estado do mapa")
    check_code(data, 0x17AD4C, "6cf302f9", "Zoom")
    check_code(data, 0x4E6F50, "1c4900e01c49002204380a50fcd108007047", "Inicializador do mapa")
    for offset in (0x17ACE2, 0x17ACEC):
        check_code(data, offset, "c046c046", "Saída do mapa")
    buffers = [(word(data, addr), word(data, size))
               for addr, size in ((0x4E6FC4, 0x17B200), (0x4E6FC8, 0x17AE34))]
    if buffers != [(0x0203BF00, 2072), (0x0203C800, 12576)]:
        raise ValueError(f"Rever buffers de estado e zoom do mapa: {buffers}")


def check_battles(data):
    # A tabela antiga de falas começa em 0x122B200. As leituras voltariam
    # a atingir a grade da Rota 90 e os gráficos dos ginásios.
    check_code(data, 0x233A3C, "00207047", "ShouldDoTrainerSlide")
    check_code(data, 0x2339C0, "1b4800230068cd22920083507047", "SetTrainerSlideMessage")
    if word(data, 0x233A30) != 0x020000D0:
        raise ValueError("SetTrainerSlideMessage perdeu a referência a gBattleStruct")

    # 64 nadadores e seis pescadores usam o banco virtual 140. O limite
    # do seletor e o limite de acesso às fichas devem coincidir.
    check_code(data, 0x112148, "004b184701841d09", "Desvio do seletor")
    check_code(data, 0x11D8400, "0349411a462901d28c207047014b18476f0700006d925108", "Seletor")
    count = FIRST_EXTRA + data[0x11D8404]
    if word(data, 0x8614C) != count - 1:
        raise ValueError("Limite de treinadores incompatível com o seletor")

    # O ID zero é a ficha vazia. As formas alternativas também têm IDs
    # internos acima do número nacional da Pokédex.
    for trainer in range(1, count):
        if trainer < FIRST_EXTRA:
            offset = NORMAL_BANK + RECORD_SIZE * trainer
        else:
            offset = EXTRA_BANK + RECORD_SIZE * (trainer - FIRST_EXTRA)
        size = data[offset + 30] >> 3 & 7
        party = word(data, offset + 8) - ROM
        if not 1 <= size <= 6 or party % 4 or not 0 <= party <= len(data) - size * MON_SIZE:
            raise ValueError(f"Equipe inválida do treinador {trainer}: {size}, {party:#x}")
        if party < MAP_DATA[1] and party + size * MON_SIZE > MAP_DATA[0]:
            raise ValueError(f"Equipe do treinador {trainer} sobrepõe dados de mapas")
        if 0xFF not in data[offset + 34:offset + 46]:
            raise ValueError(f"Nome sem terminador no treinador {trainer}")
        for slot in range(size):
            species, = unpack_from("<H", data, party + slot * MON_SIZE + 20)
            if species in (0, 0xFFFF):
                raise ValueError(f"Espécie vazia no treinador {trainer}, posição {slot + 1}")
    return count - 1


def verify_pair(folder):
    for edition in ("Normal", "Hard"):
        rom = folder / f"Pokemon-Journey-Gen1-4-{edition}.gba"
        data = rom.read_bytes()
        try:
            if len(data) != 32 * 1024 * 1024:
                raise ValueError("Tamanho inesperado da ROM")
            check_atlas(data)
            trainers = check_battles(data)
        except ValueError as error:
            raise ValueError(f"{rom.name}: {error}") from error
        print(f"Gen 1–4 {edition}: mapa, zoom e {trainers} fichas de treinador conferidos.")


if __name__ == "__main__":
    verify_pair(Path(__file__).resolve().parents[2] / "roms")
