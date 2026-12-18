"""Consultar a câmera da ROM no Unicorn 2, com a grade e os ponteiros carregados no mGBA."""

from collections import Counter
from pathlib import Path
from struct import pack, unpack
from tempfile import TemporaryDirectory
import sys
import json
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB
from unicorn.arm_const import (
    UC_ARM_REG_R0,
    UC_ARM_REG_R1,
    UC_ARM_REG_PC,
    UC_ARM_REG_LR,
    UC_ARM_REG_SP,
)
from prova import bridge, game, Run, FIELD, digest
from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[3]


def calc(c, cart):
    u = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    for addr, size in [
        (0x08000000, 0x2000000),
        (0x02000000, 0x40000),
        (0x03000000, 0x8000),
    ]:
        u.mem_map(addr, size)
        if addr == 0x08000000:
            u.mem_write(addr, cart.read_bytes())
        else:
            u.mem_write(
                addr,
                b"".join(
                    pack("<I", c.read32(addr + off) & 0xFFFFFFFF)
                    for off in range(0, size, 4)
                ),
            )
    w, h, p = unpack("<III", u.mem_read(0x03002610, 12))
    grid = unpack(f"<{w * h}H", u.mem_read(p, 2 * w * h))

    def query(x, y):
        for reg, val in (
            (UC_ARM_REG_R0, x + 7),
            (UC_ARM_REG_R1, y + 7),
            (UC_ARM_REG_LR, 0x03007001),
            (UC_ARM_REG_SP, 0x03006000),
        ):
            u.reg_write(reg, val)
        try:
            u.emu_start(0x081516A9, 0x03007000, count=12000)
        except Exception:
            print(hex(u.reg_read(UC_ARM_REG_PC)), x, y)
            raise
        assert (
            u.reg_read(UC_ARM_REG_PC) == 0x03007000
            and u.reg_read(UC_ARM_REG_SP) == 0x03006000
        )
        return u.reg_read(UC_ARM_REG_R0)

    assert (w, h) == (75, 54)
    return grid, {
        (x - 7, y - 7): query(x - 7, y - 7) for y in range(h) for x in range(w)
    }


def scene(c, ed, folder):
    cart, seed = game(ed)
    cart = folder / cart.name
    with TemporaryDirectory() as tmp:
        g = Run(c, cart, seed, Path(tmp), FIELD)
        try:
            g.warp((37, 6), 4, 37)
            c.frames(90, 0)
            return calc(c, cart)
        finally:
            c.stop()


def compare(c, ed):
    layers = ["gen1-4-guia-insignias", "gen1-4-patio-celadon", "gen1-4-mata-celadon"]
    grids, results, hashes = [], [], []
    with TemporaryDirectory() as tmp:
        rom = Path(tmp) / game(ed)[0].name
        for layer in layers:
            data = rom_at_layer(ROOT, ed, layer)
            hashes.append(digest(data))
            rom.write_bytes(data)
            grid, values = scene(c, ed, Path(tmp))
            grids.append(grid)
            results.append(values)
    original, old, new = results
    assert grids[1] == grids[2]
    edge = {pos for pos, v in zip(new, grids[2], strict=True) if v == 1023}
    assert len(edge) == 1098
    for x, y in edge:
        assert new[x, y] == original[x, y] == (28, 29, 20, 21)[2 * (y % 2) + x % 2]
    diff = {p for p in new if new[p] != old[p]}
    expected = {
        (x, y)
        for x, y in edge
        if (x < 0 and (y < 10 or 30 <= y < 40)) or (0 <= x < 32 and y >= 40)
    }
    assert diff == expected and len(diff) == 413
    counts = Counter(hex(old[p]) for p in diff)
    assert counts == {"0x12b": 224, "0x1d9": 189}
    return dict(
        roms=dict(zip(layers, hashes)),
        consultas=len(new),
        borda=len(edge),
        alteradas=len(diff),
        agua_anterior=counts,
        grade_identica=True,
        mata_original=True,
        blocos_finais=Counter(hex(new[p]) for p in edge),
    )


if __name__ == "__main__":
    lib, out = map(Path, sys.argv[1:])
    c = bridge(lib)
    result = {ed: compare(c, ed) for ed in ("Normal", "Hard")}
    out.write_text(json.dumps(result, indent=2) + "\n")
