"""Repair Gen 1–4 Pokédex locations on the surviving Lavender Surf corridor."""

import argparse
from collections import Counter
import csv
import gzip
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "Aqui/integracao-ia1-pos-166"))
from lavender_campanha import BACKGROUND, Fields, GEOMETRY, WATER
from prepare_lavender_coast_cut import CUT, TRAINERS

AREA = struct.Struct("<HHBBBB")
START, END = 0x90495C, 0x9098B4
SPECIES = (320, 321)
SITES = {0x5A51: (88, 54), 0x5A63: (81, 56), 0x5B0F: (74, 58), 0x5B20: (75, 59)}
SURVIVING = 0x5B20
NEW_POINT = (75, 60)


def water_pixels(rom):
    fields = Fields(rom)
    geometry = json.loads(gzip.decompress(GEOMETRY.read_bytes()))
    maps = json.loads((ROOT / "Aqui/integracao-ia1-pos-166/campanha-comum.json").read_bytes())
    affected = maps["Normal"]["montagem"]["mapas"]
    assert affected == maps["Hard"]["montagem"]["mapas"]
    rows = {r["name"]: r for r in geometry["chunks"] if r["name"] in affected}
    assert len(rows) == 19
    count = struct.unpack_from("<I", rom, 0x1A471C + 188)[0]
    background = set()
    for mid, y, left, right in struct.iter_unpack("<HBBB", rom[BACKGROUND : BACKGROUND + 5 * count]):
        background.update((mid, x, y) for x in range(left, right))
    # The coast cut also stranded two inlets and moved three swimmers.
    # Exclude the extra positions identified by the #180 save migration.
    inlets = ROOT / "Aqui/provas-gen1-4/ia3/lavender-v10/enseadas.tsv"
    with inlets.open() as stream:
        isolated = {
            (fields.identity[row["mapa"]], x, int(row["y"]))
            for row in csv.DictReader(stream, delimiter="\t")
            for x in range(int(row["x_inicio"]), int(row["x_fim_exclusivo"]))
        }
    assert len(isolated) == 355
    background.update(isolated)
    background.update((fields.identity[name], x, y) for _, name, x, y in TRAINERS.values())
    coverage = {}
    for name, row in rows.items():
        mid = fields.identity[name]
        ox, oy = row["origin"]
        scale = geometry["scale"]
        points = Counter(
            ((ox + x) // scale, (oy + y) // scale)
            for y in range(row["height"])
            for x in range(row["width"])
            if (mid, x, y) not in background and fields.word(name, x, y) == WATER
        )
        coverage[mid] = points
    return fields, coverage


def repair(rom):
    fields, water = water_pixels(rom)
    table = list(AREA.iter_unpack(rom[START:END]))
    output = bytearray(rom)
    changed = []
    for index, (species, mid, x, y, fixed, cap) in enumerate(table):
        if cap not in (0, 4) or not 1 <= species <= 493 or (x, y) not in CUT:
            continue
        assert species in SPECIES and (x, y) == SITES[mid] and (fixed, cap) == (0, 4)
        at = START + index * AREA.size
        if mid == SURVIVING:
            assert water[mid][NEW_POINT] and NEW_POINT not in CUT
            assert not any(
                s == species and (px, py) == NEW_POINT and c in (0, 4) for s, _, px, py, _, c in table
            )
            output[at + 4 : at + 6] = bytes(NEW_POINT)
        else:
            assert not water[mid], (mid, water[mid])
            # The native reader scans a fixed array and first compares species.
            # An empty slot cannot match any selectable Pokédex entry.
            output[at : at + AREA.size] = bytes(AREA.size)
        changed.append((species, mid))
    assert Counter(changed) == Counter((s, m) for s in SPECIES for m in SITES)
    after = list(AREA.iter_unpack(output[START:END]))
    report = []
    for mid, water_at in sorted(water.items()):
        before = [a for a in table if a[1] == mid and a[5] in (0, 4)]
        final = [a for a in after if a[1] == mid and a[5] in (0, 4)]
        assert all((a[2], a[3]) not in CUT and water_at[(a[2], a[3])] for a in final)
        report.append(
            dict(
                mapa=fields.names[divmod(mid, 256)],
                id=mid,
                casas_surf=sum(water_at.values()),
                antes=[(s, x, y) for s, _, x, y, _, _ in before],
                depois=[(s, x, y) for s, _, x, y, _, _ in final],
            )
        )
    return bytes(output), report


def build(edition, source):
    manifests = json.loads(Path(__file__).with_name("validation.json").read_bytes())[edition]
    digest = sha256(source).hexdigest()
    profile = next((p for p in manifests.values() if p["entrada"] == digest), None)
    if not profile:
        raise ValueError("Use uma das bases Gen 1–4 com Lavender identificadas no manifesto")
    result, report = repair(source)
    if sha256(result).hexdigest() != profile["saida"]:
        raise ValueError("O resultado diverge da candidata validada")
    return result, report


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=["Normal", "Hard"])
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    data, _ = build(a.edition, a.source.read_bytes())
    with a.output.open("xb") as f:
        f.write(data)
    print(sha256(data).hexdigest())
