"""Compare gated entrances before and after their persisted opening condition."""

import argparse
from registro import write_records
import csv
import ctypes
import hashlib
from pathlib import Path
import tempfile

from portas import Cart, HERE, ROOT, ROMS, Run, audit

# IDs read from the released ROM's map scripts. Expanded flags differ from Emerald.
CASES = {
    "MAP_ANCIENT_TOMB": ("flag", 0xE4, 1),
    "MAP_DESERT_RUINS": ("flag", 0xE4, 1),
    "MAP_ISLAND_CAVE": ("flag", 0xE4, 1),
    "MAP_SEALED_CHAMBER_INNER_ROOM": ("flag", 0xBA5, 1),
    "MAP_SEALED_CHAMBER_OUTER_ROOM": ("flag", 0xBA5, 1),
    "MAP_FIVE_ISLAND_ROCKET_WAREHOUSE": ("flag", 0x1A50, 1),
    "MAP_NEW_MAUVILLE_INSIDE": ("var", 0x40BA, 2),
}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=ROMS)
    p.add_argument("rom", type=Path)
    p.add_argument("bridge", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    data = a.rom.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    assert sha == ROMS[a.edition]
    battery = (
        ROOT
        / "Aqui/provas-ia2-gen1-4/24-insignias"
        / (a.edition.lower() + "-24-insignias.sav")
    )
    cart = Cart(data)
    c = ctypes.CDLL(str(a.bridge.resolve()))
    with (HERE / "indices.tsv").open() as f:
        rows = {r["map_id"]: r for r in csv.DictReader(f, delimiter="\t")}
    results = []
    for name, (kind, identifier, value) in CASES.items():
        result = {
            "map_id": name,
            "condicao": kind,
            "id": hex(identifier),
            "valor_aberto": value,
        }
        for opened in (False, True):
            with tempfile.TemporaryDirectory() as td:
                r = Run(c, a.rom.resolve(), battery, Path(td), 0x081A7A31)
                try:
                    save = c.read32(0x030052CC)
                    if kind == "flag":
                        assert not r.flag(identifier)
                        if opened:
                            addr = save + 0x1E30 + identifier // 8
                            c.write8(addr, c.read8(addr) | (1 << (identifier % 8)))
                    else:
                        assert r.var(identifier) == 0
                        if opened:
                            c.write16(save + 0x2198 + 2 * (identifier - 0x4000), value)
                    result["depois" if opened else "antes"] = audit(
                        r, cart, battery, rows[name]
                    )
                finally:
                    c.stop()
        results.append(result)
        print(
            a.edition,
            name,
            result["antes"]["status"],
            result["depois"]["status"],
            flush=True,
        )
    write_records(a.output, a.edition, sha, "results", results)


if __name__ == "__main__":
    main()
