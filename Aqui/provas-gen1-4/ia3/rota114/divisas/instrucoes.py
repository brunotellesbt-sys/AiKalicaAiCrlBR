"""Executar o desvio Thumb e as instruções substituídas com Unicorn 2."""

import json
import sys
from hashlib import sha256
from pathlib import Path

from unicorn import UC_ARCH_ARM, UC_HOOK_CODE, UC_MODE_THUMB, Uc
from unicorn.arm_const import (
    UC_ARM_REG_R0,
    UC_ARM_REG_R3,
    UC_ARM_REG_R4,
    UC_ARM_REG_R6,
    UC_ARM_REG_SP,
)

ROOT = Path(__file__).resolve().parents[5]
SITE, END, SP = 0x08151786, 0x08151724, 0x03004000


def check(rom):
    core = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    core.mem_map(0x08000000, len(rom))
    core.mem_write(0x08000000, rom)
    core.mem_map(0x02001000, 0x1000)
    core.mem_map(SP, 0x1000)
    stop = []

    def halt(core, pc, size, user):
        stop.append(pc)
        core.emu_stop()

    for pc in (END, SITE + 4):
        core.hook_add(UC_HOOK_CODE, halt, begin=pc, end=pc)
    reads = []
    for layout in [0x089E8774, 0x094B3D84]:
        core.mem_write(0x02001AA0, layout.to_bytes(4, "little"))
        for y in range(45):
            for x in range(22):
                stop.clear()
                core.mem_write(SP, b"X" * 32)
                for reg, value in [
                    (UC_ARM_REG_SP, SP),
                    (UC_ARM_REG_R4, x),
                    (UC_ARM_REG_R6, y),
                    (UC_ARM_REG_R0, 1023),
                ]:
                    core.reg_write(reg, value)
                core.emu_start(SITE | 1, 0, count=40)
                assert core.reg_read(UC_ARM_REG_SP) == SP
                assert (
                    core.reg_read(UC_ARM_REG_R4) == x
                    and core.reg_read(UC_ARM_REG_R6) == y
                )
                if layout == 0x089E8774 and x < 5 and y >= 39:
                    assert stop == [END] and core.reg_read(UC_ARM_REG_R0) == 0x1170
                    assert core.mem_read(SP, 32) == b"X" * 32
                    reads.append([x - 7, y - 7])
                else:
                    assert (
                        stop == [SITE + 4]
                        and core.reg_read(UC_ARM_REG_R3) == (x - 7) & 0xFFFFFFFF
                    )
                    assert (
                        core.mem_read(SP, 32)
                        == b"X" * 12
                        + (x - 7).to_bytes(4, "little", signed=True)
                        + b"X" * 16
                    )
    return {"rom": sha256(rom).hexdigest(), "queries": 2 * 22 * 45, "projected": reads}


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    sys.path.insert(0, str(ROOT / "tools/hoenn"))
    from gen1_4_downloads import rom_at_layer

    result = {
        ed: check(rom_at_layer(ROOT, ed, "gen1-4-camera-114"))
        for ed in ("Normal", "Hard")
    }
    Path(sys.argv[1]).write_text(json.dumps(result, indent=2) + "\n")
