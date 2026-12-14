"""Check preserved campaign data and audit the terrain monitored in #234."""

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [
    str(ROOT / p)
    for p in [
        "tools/hoenn",
        "mods/hoenn/gen1-4-npc-117",
        "mods/hoenn/gen1-4-plantas",
        "Aqui/ia5-camaras-e-treino/habitats-234",
    ]
]
import montar_plantas as gyms
import quadros as npc
from habitats import cells, numbers, path_for, summarize
from trechos import EXTRA_GYMS, PRIMARY


def compare(ed, previous, output):
    assert gyms.install(previous, ed) == output
    assert npc.sha(output[npc.START : npc.END]) == npc.AFTER
    # Complete ranges reserved for the lunar campaign, ports, halls and Silph.
    frozen = {}
    for a, b in [(0x4DC000, 0x4E7800), (0x4E7A00, 0x4F0000)]:
        assert previous[a:b] == output[a:b]
        frozen[f"{a:06x}..{b - 1:06x}"] = gyms.digest(output[a:b])
    assert summarize(previous) == summarize(output)
    results = {}
    for mid in PRIMARY:
        old, links = cells(previous, mid)
        new, next_links = cells(output, mid)
        assert links == next_links and old.keys() == new.keys()
        diff = sum(old[p] != new[p] for p in old)
        assert (diff > 0) == (mid in EXTRA_GYMS), (numbers(mid), diff)
        assert all(old[p][2] == new[p][2] for p in old)
        results[numbers(mid)] = diff
    return {
        "preserved": frozen,
        "base_245": gyms.digest(previous),
        "rom_sha256": gyms.digest(output),
        "npc_117": npc.sha(output[npc.START : npc.END]),
        "changed_cells": results,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("base245", "roms"):
        parser.add_argument(key, type=Path)
    a = parser.parse_args()
    reports = {}
    for ed in gyms.EDITIONS:
        reports[ed] = compare(
            ed,
            *(
                (directory / path_for(ed)).read_bytes()
                for directory in (a.base245, a.roms)
            ),
        )
        print(
            ed,
            len(PRIMARY),
            [mid for mid, diff in reports[ed]["changed_cells"].items() if diff],
        )
    (HERE / "composicao.json").write_text(json.dumps(reports, indent=2) + "\n")
