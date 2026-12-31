"""Habilitar as evoluções das famílias das gerações 1–4 no seletor do jogador."""
from pathlib import Path
from runpy import run_path
from struct import pack, pack_into, unpack_from
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-pedras-385"
previous = run_path(str(BASE / "montar.py"))
transform = previous["transform"]
call = run_path(str(HERE.parent / "gen1-4-foz/hooks.py"))["call"]
INFO = 0xAAF110
ROM = 0x08000000
# A exceção antiga de Kleavor e a folga entre Wally e o Atlas.
START, LEARN, END = 0x4EAD80, 0x4EADC0, 0x4EAE00
OLD = bytes.fromhex("064b984207d15b467b2b04d1044b984501d101207047034b18470000840300001b03000089961708")
SITES = (0x1C931C, 0x1C93B2, 0x1C9448, 0x1C94D6, 0x1C958E, 0x1C9612)
# IDs internos. Dudunsparce tem duas formas.
TARGETS = (700, 862, 863, 864, 865, 866, 899, 900, 901, 903, 904, 1370, 1371, 1372, 1373, 1374)


def install(data, edition):
    return transform(data, edition, False, HERE)


def parent(data, edition):
    return transform(data, edition, True, HERE)


# As duas formas sem tipo Água só tinham famílias disponíveis via Surf.
# Usar a mesma lista local de nove exceções, acrescida de Corsola-G e Wooper-P.
SWIMMERS = (298, 691, 781, 852, 853, 875, 904, 998, 1224, 986, 1405)
WATER = 0x179A0A
OLD_WATER = bytes.fromhex("154b984216d0013398420dd2134b984210d017d8e43bff3b98420bd0104b9c4660444342584106e00e4b984202d0e233")


def lookup(targets, fallback=0):
    # Thumb ARM7TDMI. R0 contém o ID interno. R1 percorre a tabela de meias palavras.
    # Em caso de falha, delegar à rotina original ou devolver zero conforme o chamador.
    code = pack("<12H",
                0xA106 if fallback else 0xA105,  # adr r1, destinos
                0x2200 + 2 * len(targets),       # movs r2, tamanho em bytes
                0x3A02, 0x5A8B, 0x4298, 0xD003,  # subs r2, #2 / ldrh r3, [r1,r2] / cmp / beq aceita
                0x2A00, 0xD1F9,                  # cmp r2, #0 / bne próximo
                *((0x4B01, 0x4718) if fallback else (0x2000, 0x4770)),
                0x2001, 0x4770)                  # aceita: movs r0, #1 / bx lr
    if fallback:
        code += pack("<I", fallback)
    return code + pack(f"<{len(targets)}H", *targets)


def patch(data):
    if data[START:END] != OLD.ljust(END - START, b"\0"):
        raise ValueError("Área de Kleavor e Wally alterada")
    out = bytearray(data)
    # Conservar o teste de ambos os tipos e seu retorno nativo em 0x179A3E.
    # A nova lista começa alinhada a quatro bytes, depois do nop.
    water = pack("<H", 0x46C0) + lookup(SWIMMERS)
    if len(water) != len(OLD_WATER) or data[WATER:WATER+len(water)] != OLD_WATER:
        raise ValueError("Exceções de Surf divergentes")
    out[WATER:WATER+len(water)] = water
    # Liberar só no seletor de evolução. O limite nacional dos encontros continua em 493.
    code = lookup(TARGETS, 0x08179689)
    if START + len(code) > LEARN:
        raise ValueError("Seletor grande demais")
    out[START:START + len(code)] = code
    # O primeiro BL já apontava para a exceção de Kleavor. Os outros vão para o filtro nativo.
    for site, old in zip(SITES, ("21f330fd", "b0f769f9", "b0f71ef9", "b0f7d7f8", "b0f77bf8", "b0f739f8"), strict=True):
        if data[site:site+4] != bytes.fromhex(old):
            raise ValueError(f"Chamada inesperada em {site:#x}")
        out[site:site+4] = call(START, site)

    def replace(species, size, index, before, after):
        pos, rows = previous["table"](data, species, size)
        if unpack_from("<HHH", rows[index]) != before:
            raise ValueError(f"Evolução inesperada em {species}")
        pack_into("<HHHxxI", out, pos + index * 12, *after, 0)

    for index, (target, stone) in enumerate(((700, 218), (196, 220), (197, 219)), 3):
        replace(133, 8, index, (1, 0, target), (3, stone, target))
    replace(57, 1, 0, (1, 0, 1370), (1, 35, 1370))
    replace(234, 1, 0, (1, 0, 899), (1, 21, 899))
    replace(217, 2, 0, (3, 797, 901), (1, 40, 901))
    replace(979, 1, 0, (7, 0, 865), (1, 28, 865))

    # Stantler não aprendia Psyshield Bash. Manter Take Down no mesmo nível e
    # os demais golpes. A lista original termina logo antes da próxima espécie.
    field = INFO + 260 * 234 + 148
    pointer, = unpack_from("<I", data, field)
    old = data[pointer - ROM:pointer - ROM + 56]
    if pointer != ROM + 0xB4835C or old[24:28] != pack("<HH", 36, 21) or old[-4:] != pack("<HH", 65535, 0):
        raise ValueError("Lista de Stantler divergente")
    moves = old[:28] + pack("<HH", 756, 21) + old[28:]
    if LEARN + len(moves) > END:
        raise ValueError("Lista invade o Atlas")
    out[LEARN:LEARN + len(moves)] = moves
    pack_into("<I", out, field, ROM + LEARN)
    return bytes(out)


if __name__ == "__main__":
    build = run_path(str(ROOT / "tools/hoenn/build_gen1_4_reversible.py"))["build_pair"]
    build(Path(sys.argv[1]), Path(sys.argv[2]), BASE / "manifest.json", patch, {})
