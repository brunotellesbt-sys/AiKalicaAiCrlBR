"""Ensaio privado da transição v12 → v13 na campanha com Harden. Sem exportar a ROM."""

import argparse
import ctypes
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from partidas_ia1 import HERE, IA4, LUA, SEA, at, border, digest, play
from retomar_ia1 import CURRENT

sys.path.insert(0, str(IA4 / "lavender/transferencia"))
from transferir import attach, BEACH, TERRAIN_SHA
from margem import fixture_chart
from partidas import FLAGS, inputs
from teste import paddle
from test_lavender_save_migration import latest_save_block
from cavernas import assemble, patch
from costa_teste import fixture

HOOK, BANK = 0x188D34, 0x4F3400
GRID_SHA = TERRAIN_SHA


def candidate(data, ed, *, register=None, manifest=CURRENT / "manifest.json"):
    assert digest(data) == json.loads(manifest.read_bytes())[ed]["rom_sha256"]
    coast = fixture(data, BEACH, register=register)
    with ZipFile(LUA / "provas.zip") as archive:
        fixture_chart(coast, archive, ed)
    rom = bytearray(attach(coast))
    layout = patch.ptr(rom, patch.header(rom, *BEACH))
    start = patch.ptr(rom, layout + 12)
    assert digest(rom[start:start + 53 * 56 * 2]) == GRID_SHA
    assert rom[0x1A7FF8:0x1A8022] == data[0x1A7FF8:0x1A8022]
    assert rom[HOOK:HOOK+8] == bytes.fromhex("95f7b4fb0b280ad9")
    assert rom[0x18906C:0x189070] == bytes.fromhex("00010001")
    code = assemble((HERE / "migracao.s").read_text())
    assert len(code) <= 256 and not any(rom[BANK:BANK+256])
    rom[BANK:BANK+len(code)] = code
    rel = BANK - HOOK - 4
    assert 0 < rel < 0x400000 and rel % 2 == 0
    struct.pack_into("<HH", rom, HOOK, 0xF000 | (rel >> 12), 0xF800 | ((rel >> 1) & 2047))
    for offset in (0x189030, 0x1A2A64):
        assert rom[offset:offset+2] == bytes.fromhex("0c21")
        rom[offset] = 13
    return bytes(rom)


def trial(core, games, ed, tmp, z, *, build=candidate):
    base = games / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    original = base.read_bytes()
    result = build(original, ed)
    rom = tmp / "test.gba"
    rom.write_bytes(result)
    cases = []
    for x in range(1, 7):
        seed = tmp / "start.sav"
        seed.write_bytes(z.read(f"Surf/Porto-{x}.sav"))
        with play(core, rom, seed, tmp) as g:
            at(g, SEA, (x, 0), True)
            assert g.var(0x40dc) == 13 and border(core, x) == 0x112b, (g.var(0x40dc), border(core, x))
            g.walk("up", 1)
            at(g, BEACH, (x + 7, 55), True)
            saved = tmp / "beach.sav"
            g.save_continue(saved)
            assert g.var(0x40dc) == 13
            at(g, BEACH, (x + 7, 55), True)
            g.walk("down", 1)
            at(g, SEA, (x, 0), True)
            cases.append(dict(x=x, origin=digest(seed.read_bytes()), beach=digest(saved.read_bytes())))
            print(ed, x, "Sea000 → 96.6 → Continue → Sea000", flush=True)
    legacy = {}
    with ZipFile(LUA / "provas.zip") as proof, ZipFile(LUA / "compatibilidade.zip") as pairs:
        for label, raw, room, xy, version in inputs(ed, proof, pairs):
            seed.write_bytes(raw)
            old = latest_save_block(raw)
            assert struct.unpack_from("<hhBB", old) == (*xy, *room)
            assert struct.unpack_from("<H", old, 0x2350)[0] == version
            with play(core, rom, seed, tmp) as g:
                surf = room == SEA or xy[1] >= 23
                for after in (False, True):
                    if after:
                        g.save_continue(saved)
                        block = latest_save_block(saved.read_bytes())
                        assert old[FLAGS] == block[FLAGS] and struct.unpack_from("<H", block, 0x2350)[0] == 13
                    assert g.var(0x40DC) == 13
                    at(g, room, xy, surf)
                if room == SEA:
                    assert border(core, xy[0]) == 0x112b
                    paddle(g, "up", 1)
                    at(g, BEACH, (xy[0] + 7, 55), True)
                    paddle(g, "down", 1)
                elif xy[1] == 55:
                    paddle(g, "down", 1)
                    at(g, SEA, (xy[0] - 7, 0), True)
                    paddle(g, "up", 1)
                at(g, room, xy, surf)
                legacy[label] = dict(origin=digest(raw), version=version, save=digest(saved.read_bytes()))
                print(ed, label, version, "→ 13", flush=True)
    assert len(legacy) == 29
    return dict(parent=digest(original), trial=digest(result), grid=GRID_SHA, cases=cases, legacy=legacy)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("games", "bridge", "out"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    core = ctypes.CDLL(str(args.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    report = {}
    for edition in ("Normal", "Hard"):
        with TemporaryDirectory() as d, ZipFile(HERE / "provas" / f"{edition}.zip") as z:
            report[edition] = trial(core, args.games.resolve(), edition, Path(d), z)
    args.out.write_text(json.dumps(report, indent=2) + "\n")
