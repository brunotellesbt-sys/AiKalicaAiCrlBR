"""Reabre as 117 baterias por edição com os três reparos locais sobre o #210."""

import argparse
import ctypes
import json
import struct
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from regiao import HERE, apply, fix, sha

FIELD_TEST = HERE.parents[2] / "Aqui/provas-ia2-gen1-4/rodada-144"
sys.path.insert(0, str(FIELD_TEST))
from percorrer import FIELD, GROUPS, Field


def compose(source, edition):
    result = bytearray(source)
    changes = {}
    for folder in ("gen1-4-reaprendizado", "gen1-4-fachadas", HERE.name):
        directory = HERE.parent / folder
        meta = json.loads((directory / "manifest.json").read_bytes())[edition]
        patch = (directory / f"{edition}.bps").read_bytes()
        assert sha(source) == meta["parent_sha256"] and sha(patch) == meta["bps_sha256"]
        target = apply(patch, source)
        assert sha(target) == meta["rom_sha256"] and len(target) == len(source)
        if folder == HERE.name:
            expected_result = fix(bytes(result))
        count = 0
        for start in range(0, len(source), 4096):
            if source[start : start + 4096] == target[start : start + 4096]:
                continue
            for i in range(start, start + 4096):
                if source[i] != target[i]:
                    assert source[i] == result[i], (folder, hex(i))
                    result[i] = target[i]
                    count += 1
        if folder == HERE.name:
            assert expected_result == result
        changes[folder] = count
    return bytes(result), changes


def section(rom, group, number):
    def ptr(pos):
        return struct.unpack_from("<I", rom, pos)[0] - 0x08000000

    return rom[ptr(ptr(GROUPS + 4 * group) + 4 * number) + 20]


def replay(edition, source, bridge):
    data, changes = compose(source, edition)
    c = ctypes.CDLL(str(bridge.resolve()))
    c.read32.restype = ctypes.c_uint32
    rows = []
    with TemporaryDirectory() as temp, ZipFile(FIELD_TEST / f"{edition}.zip") as z:
        directory = Path(temp)
        rom = directory / "local.gba"
        save = directory / "old.sav"
        rom.write_bytes(data)
        for name in sorted(n for n in z.namelist() if n.endswith(".sav")):
            entry = json.loads(z.read(name[:-4] + ".json"))
            raw = z.read(name)
            assert entry["save_sha256"] == sha(raw) and entry["edicao"] == edition
            save.write_bytes(raw)
            try:
                g = Field(c, rom, save, directory, FIELD)
                loc = entry["grupo_numero"]
                sec = section(data, *loc)
                expected = int(88 <= sec <= 191 or 209 <= sec <= 212)
                actual = c.read8(0x030067D1)
                assert g.unlocked() and list(g.location()) == loc, (name, g.location())
                assert list(g.position()) == entry["depois_continue"], (name, g.position())
                assert g.progress() == entry["progresso"], (name, g.progress())
                assert c.read8(0x02001AA0 + 20) == sec and expected == actual, (name, sec, actual)
                print(name, sec, actual, file=sys.stderr, flush=True)
                rows.append([name, sec, actual])
            finally:
                c.stop()
    assert len(rows) == 117
    return {"edicao": edition, "rom_sha256": sha(data), "bytes_alterados": changes, "retomadas": rows}


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", choices=["Normal", "Hard"])
    parser.add_argument("rom", type=Path)
    parser.add_argument("bridge", type=Path)
    args = parser.parse_args()
    report = replay(args.edition, args.rom.read_bytes(), args.bridge)
    print(json.dumps(report, ensure_ascii=False))
