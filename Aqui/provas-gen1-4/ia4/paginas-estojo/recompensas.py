"""Confere as insígnias do #235 com o leitor e o contador Thumb do cartão do #266."""

import json
import sys
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack_from
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
if str(ROOT / "tools/hoenn") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools/hoenn"))
from gen1_4_downloads import rom_at_layer
from water_path_saves import FLAGS, PAYLOAD, slots

ARCHIVE = HERE.parent / "plantas-235/provas.zip"
LAYER = "gen1-4-paginas-estojo"
REGIONS = ("HOENN", "KANTO", "EXTRA")
FLAG_IDS = (*range(0xB5D, 0xB65), *range(0x1AB0, 0x1AB8), *range(0x1040, 0x1048))
FULL = (1 << 24) - 1


def require(condition, message):
    if not condition:
        raise ValueError(message)


def active(block, flag):
    return bool(block[FLAGS.start + flag // 8] & (1 << (flag % 8)))


def badge_mask(block):
    return sum(active(block, flag) << n for n, flag in enumerate(FLAG_IDS))


def recorded(archive, edition):
    """Os oito ensaios recomeçam da mesma bateria, cada um com uma revanche."""
    seed = archive.read(f"{edition}/circuito.sav")
    initial = slots(seed)[1]
    origin = sha256(seed).hexdigest()
    for i in range(8):
        name = f"{edition}/percurso/{i}"
        route = json.loads(archive.read(name + "-route.json"))
        require(
            route["edition"] == edition and route["battery"] == origin, name + " origem"
        )
        require(route["leader"] == 1760 + i and route["room"] == [87, i], name)
        trainers = [student["trainer"] - 1760 for student in route["students"]]
        require(trainers == list(range(9 + 4 * i, 13 + 4 * i)), name + " treinadores")
        prior, middle = slots(archive.read(name + "-meio.sav"))
        previous, final = slots(archive.read(name + "-volta.sav"))
        require(prior == initial and previous == middle, name + " sequência dos saves")
        before, after = (record[1][PAYLOAD:] for record in (middle, final))
        for block, point, location in (
            (before, route["save"], [87, i]),
            (after, route["returned"], route["exterior"]),
        ):
            require(
                unpack_from("<hhBB", block) == (*point, *location), name + " posição"
            )
            require(
                unpack_from("<HH", block, 0x1600) == (point[0] + 7, point[1] + 7),
                name + " jogador",
            )
        require(
            [active(before, 0x1000 + t) for t in trainers]
            == [True, True, False, False],
            name + " abordagem",
        )
        # O terceiro e o quarto treinador, o líder, a insígnia e a recompensa.
        expected = bytearray(before[FLAGS])
        for flag in (
            0x1000 + trainers[2],
            0x1000 + trainers[3],
            0x1000 + i,
            0x1040 + i,
            0x1048 + i,
        ):
            require(not active(before, flag), name + " progresso antecipado")
            expected[flag // 8] |= 1 << (flag % 8)
        require(after[FLAGS] == expected, name + " progresso na volta")
        require(
            badge_mask(before) == FULL ^ (1 << (16 + i)) and badge_mask(after) == FULL,
            name + " insígnias",
        )
        yield route["key"], before, after


def synthetic(mask):
    block = bytearray(FLAGS.stop)
    for bit, flag in enumerate(FLAG_IDS):
        if mask & (1 << bit):
            block[FLAGS.start + flag // 8] |= 1 << (flag % 8)
    return bytes(block)


def reader(rom):
    """Executa apenas a leitura das insígnias e a formação das três legendas."""
    from unicorn import UC_ARCH_ARM, UC_MODE_THUMB, Uc
    from unicorn.arm_const import (
        UC_ARM_REG_LR,
        UC_ARM_REG_PC,
        UC_ARM_REG_R6,
        UC_ARM_REG_R7,
        UC_ARM_REG_R9,
        UC_ARM_REG_SP,
    )

    core = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    core.mem_map(0x08000000, len(rom))
    core.mem_write(0x08000000, rom)
    core.mem_map(0x02000000, 0x40000)
    core.mem_map(0x03000000, 0x8000)
    card, pointer = 0x02030000, 0x0203B9D0
    core.mem_write(pointer, pack("<I", card))
    core.mem_write(0x030052CC, pack("<I", 0x02000000))

    def run(start, end):
        core.emu_start(start | 1, end, count=14000)
        require(core.reg_read(UC_ARM_REG_PC) == end, f"Desvio antes de {end:#x}")

    def check(block):
        mask = badge_mask(block)
        core.mem_write(0x02000000, block[: FLAGS.stop])
        core.mem_write(card, bytes(96))
        core.reg_write(UC_ARM_REG_SP, 0x03007000)
        core.reg_write(UC_ARM_REG_R6, pointer)
        run(0x0822EF1E, 0x0822EF3A)
        found = core.mem_read(card + 17, 24)
        require(
            found == bytes((mask >> n) & 1 for n in range(24)),
            "Insígnia fora de posição",
        )
        for page, region in enumerate(REGIONS):
            core.mem_write(card + 14, bytes([page]))
            core.reg_write(UC_ARM_REG_R9, pointer)
            core.reg_write(UC_ARM_REG_R7, 0x0921DFD4)
            core.mem_write(0x0203AEC0, bytes(64))
            # Pula apenas a cópia da paleta. Conversão e expansão dos textos são nativas.
            run(0x0822E8D0, 0x081A8AF4)
            run(core.reg_read(UC_ARM_REG_LR), 0x0822E934)
            count = ((mask >> (8 * page)) & 255).bit_count()
            expected = (
                f"L<{page + 1}/3>R  {region} {count}/8 TOTAL {mask.bit_count()}/24"
            )
            data = core.mem_read(0x0203AEC0, 64)
            actual = decode(data[: data.index(255)])
            require(actual == expected, f"Esperado {expected!r}, recebido {actual!r}")

    return check


def decode(data):
    chars = {0: " ", 0x7B: "<", 0x7C: ">", 0xBA: "/"}
    for base, alphabet in [(0xA1, "0123456789"), (0xBB, "ABCDEFGHIJKLMNOPQRSTUVWXYZ")]:
        chars.update(enumerate(alphabet, base))
    return "".join(chars[c] for c in data)


def verify(edition):
    rom = rom_at_layer(ROOT, edition, LAYER)
    meta = json.loads((ROOT / "mods/hoenn" / LAYER / "manifest.json").read_bytes())
    require(sha256(rom).hexdigest() == meta[edition]["rom_sha256"], edition)
    check = reader(rom)
    with ZipFile(ARCHIVE) as archive:
        for leader, before, after in recorded(archive, edition):
            check(before)
            check(after)
            print(edition, leader, "23/24 → 24/24")
    # Todos os totais e todos os quadros isolados, com e sem a insígnia.
    patterns = {(1 << n) - 1 for n in range(25)}
    patterns.update(1 << n for n in range(24))
    patterns.update(FULL ^ (1 << n) for n in range(24))
    for mask in sorted(patterns):
        check(synthetic(mask))
    print(edition, len(patterns), "combinações sintéticas, três páginas cada")
    # Trocar os dois primeiros IDs extras mantém 23/24 e 7/8. Só a casa muda.
    table = 0x8A9DBC
    require(
        unpack_from("<8H", rom, table) == FLAG_IDS[16:], "Tabela de insígnias extras"
    )
    swapped = (
        rom[:table]
        + rom[table + 2 : table + 4]
        + rom[table : table + 2]
        + rom[table + 4 :]
    )
    try:
        reader(swapped)(synthetic(FULL ^ (1 << 16)))
    except ValueError as error:
        if str(error) != "Insígnia fora de posição":
            raise
        print(edition, "troca de Morty e Whitney detectada")
    else:
        raise ValueError("O teste aceitou duas insígnias em posições trocadas")


if __name__ == "__main__":
    for edition in ("Normal", "Hard"):
        verify(edition)
