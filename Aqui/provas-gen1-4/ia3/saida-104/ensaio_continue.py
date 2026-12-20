"""Teste isolado de Continue. Variar posições em RAM, sem gravar baterias."""

import json
import sys
from hashlib import sha256
from pathlib import Path
from struct import pack, pack_into, unpack_from

from unicorn import UC_ARCH_ARM, UC_MODE_THUMB, Uc
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_SP

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "tools/hoenn"))
from gen1_4_downloads import rom_at_layer
from water_path_saves import PAYLOAD, slots

LAYER = "gen1-4-saida-104"
BLOCK = 0x02020000
ACTORS = 0x02001590
SAVED_ACTORS = slice(0x15F0, 0x15F0 + 16 * 36)
CACHE = slice(52, 52 + 512)


def executor(rom):
    """Invocar o ponteiro da ROM e parar na entrada do Continue anterior."""
    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    for addr, size in (
        (0x02000000, 0x40000),
        (0x03000000, 0x8000),
        (0x08000000, len(rom)),
    ):
        cpu.mem_map(addr, size)
    cpu.mem_write(0x08000000, rom)
    cpu.mem_write(0x030052CC, pack("<I", BLOCK))
    entry = unpack_from("<I", rom, 0x4EF920)[0]
    assert entry == 0x0851ED21

    def resume(block):
        cpu.mem_write(BLOCK, bytes(block))
        cpu.mem_write(ACTORS, bytes(block[SAVED_ACTORS]))
        cpu.reg_write(UC_ARM_REG_SP, 0x03007000)
        cpu.reg_write(UC_ARM_REG_LR, 0x08000001)
        cpu.emu_start(entry, 0x08477C80, count=50000)
        assert cpu.reg_read(UC_ARM_REG_PC) == 0x08477C80
        assert cpu.reg_read(UC_ARM_REG_SP) == 0x03007000
        assert cpu.reg_read(UC_ARM_REG_LR) == 0x08000001
        result = cpu.mem_read(BLOCK, len(block))
        assert cpu.mem_read(ACTORS, 16 * 36) == result[SAVED_ACTORS]
        return result

    return resume


def fixture(path, key):
    block = bytearray(slots(path.read_bytes())[1][1][PAYLOAD : PAYLOAD + 0x2000])
    assert tuple(block[4:6]) == key
    assert block[0x15F8] == 255
    return block


def move(block, x, y):
    pack_into("<HH", block, 0, x, y)
    for offset in (12, 16, 20):
        pack_into("<HH", block, 0x15F0 + offset, x + 7, y + 7)


def vermilion(edition, rom, resume):
    sample = fixture(
        HERE.parent / "recifes-vermilion" / edition / "antigo-antes.sav", (37, 5)
    )

    # Primeira casa do recorte de 15 por 14, centrado no destino em y=32.
    def window(x):
        start = 0x137CB98 + 2 * (25 * 48 + x - 7)
        return b"".join(rom[i : i + 30] for i in range(start, start + 14 * 96, 96))

    checked = rescued = 0
    for y in range(32, 40):
        for x in range(48):
            for height in (1, 3):
                block = sample.copy()
                move(block, x, y)
                block[0x15FB] = (block[0x15FB] & 240) | height
                result = resume(block)
                if height == 1 and 33 <= y <= 38:
                    # A janela precisa caber inteira no mapa e evitar o barco.
                    if x <= 24:
                        dest = min(19, max(7, x))
                    else:
                        dest = 37 if 33 <= x <= 36 else min(40, max(27, x))
                    move(block, dest, 32)
                    block[52:472] = window(dest)
                    assert unpack_from("<H", result, 52 + 2 * (7 * 15 + 7))[0] == 0x112B
                    assert resume(result) == result
                    rescued += 1
                else:
                    # A tabela antiga pode atualizar a vista mesmo sem resgate.
                    block[52:472] = result[52:472]
                assert block == result, (edition, x, y, height)
                checked += 1
    print(
        edition,
        "· Vermilion ·",
        checked,
        "casos e",
        rescued,
        "resgates com segunda chamada",
    )


def route104(edition, resume):
    sample = fixture(HERE / edition / "antigo.sav", (0, 19))
    checked = cleared = 0
    for x in range(11):
        for y in range(36, 60):
            for stale in (True, False):
                block = sample.copy()
                move(block, x, y)
                block[CACHE] = pack("<H", 0x1170) * 256
                for row in range(45, 50):
                    i, j = 1 - x + 7, row - y + 7
                    if stale and 0 <= i < 15 and 0 <= j < 14:
                        pack_into("<H", block, 52 + 2 * (15 * j + i), 0x15F9)
                result = resume(block)
                if stale and x <= 8 and 39 <= y <= 56:
                    block[CACHE] = bytes(512)
                    cleared += 1
                assert block == result, (edition, x, y, stale)
                checked += 1
    print(
        edition,
        "· Rota 104 ·",
        checked,
        "casos e",
        cleared,
        "janelas obsoletas descartadas",
    )


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Execute sem -O para verificar as asserções.")
    manifest = json.loads((ROOT / "mods/hoenn" / LAYER / "manifest.json").read_bytes())
    for ed in ("Normal", "Hard"):
        raw = rom_at_layer(ROOT, ed, LAYER)
        assert sha256(raw).hexdigest() == manifest[ed]["rom_sha256"]
        run = executor(raw)
        vermilion(ed, raw, run)
        route104(ed, run)
