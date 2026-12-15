"""Audit the #248 batteries, walks, AREA screens and wild draws without an emulator."""

import argparse
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from conferir_234 import SEEDS, image, saved
from costa import KEYS, LANES, PALLET, ROUTE, WATER, reverse
from habitats import HERE, ROOT, EDITIONS, cells, digest, markers, path_for
from trechos import COAST

MANIFEST = ROOT / "mods/hoenn/gen1-4-pallet-rota115/manifest.json"
ARCHIVE = HERE / "costa-248.zip"
PINS = {PALLET: [33, 48], ROUTE: [19, 77], WATER: [198, 97]}
# Allowed species in the three phases, independent of the ROM under test.
SEA = {
    PALLET: ({278}, {278, 279}, {279}),
    ROUTE: ({170}, {170, 171}, {171}),
    WATER: ({456}, {456, 457}, {457}),
}
LAND = {
    ROUTE: ({417}, {417}, {417}),
    WATER: ({206, 403}, {206, 403, 404}, {206, 404, 405}),
}
METHODS = {mid: {"1": SEA[mid], "3": SEA[mid]} for mid in COAST}
for mid, phases in LAND.items():
    METHODS[mid]["0"] = phases
SPECIES = {mid: set().union(*SEA[mid], *LAND.get(mid, ())) for mid in COAST}


def draws(report):
    assert set(report) == set(map(str, COAST))
    for mid in COAST:
        row = report[str(mid)]
        assert row["dono"] == mid and row["habitat"] == sorted(SPECIES[mid])
        assert len(row["fases"]) == 3
        for phase, methods in enumerate(row["fases"]):
            assert methods.keys() == METHODS[mid].keys()
            for kind, counts in methods.items():
                assert sum(counts.values()) == 48 and min(counts.values()) > 0
                assert set(map(int, counts)) <= METHODS[mid][kind][phase], (mid, kind, phase)
                if mid == WATER and kind == "0":
                    assert "206" in counts  # Dunsparce remains available at the Gen 4 cap.


def menu(data, read, points):
    counts = data["contagens"]
    assert len(counts) == 493 and sum(counts) == 977
    assert [i for i, n in enumerate(counts, 1) if not n] == [489]
    assert set(data["menu"]) == {str(s) for group in SPECIES.values() for s in group}
    for mid, group in SPECIES.items():
        for dex in group:
            row = data["menu"][str(dex)]
            n = counts[dex - 1]
            assert n == row["registros"] and row["passos_zoom"] == (n * 2 if n > 1 else n)
            pages = [min(n - i, 32) for i in range(0, n, 32)]
            assert row["paginas"] == pages and len(set(row["rodapes"])) == len(pages)
            for i in range(1, len(pages) + 1):
                image(read(f"dex/campanha-{dex}-pagina-{i}.png"))
            (pin,) = row["mapas"]
            assert pin[:3] == [mid, *PINS[mid]] and 1 <= pin[3] <= n
            assert 0 <= pin[4] < 240 and 24 <= pin[5] < 136
            image(read(f"dex/campanha-{dex}-mapa-{mid}.png"))
            if points is not None:
                assert points[dex][pin[3] - 1] == tuple(pin[:3])
            if dex in (456, 457):
                assert n == row["centros_conferidos"] == 131 and pin[3] == 129
                assert row["centro_amarelo_32"]
                for index in (32, 99, 130):
                    image(read(f"dex/campanha-{dex}-zoom-{index}.png"))


def terrain(raw, counts):
    points = {s: [] for s in range(1, 494)}
    for dex, mid, x, y, flag in markers(raw):
        if mid in COAST:
            assert (x, y) == tuple(PINS[mid]) and not flag
        points[dex].append((mid, x, y))
    assert [len(row) for row in points.values()] == counts
    for mid in COAST:
        assert {s for s, rows in points.items() if any(r[0] == mid for r in rows)} == SPECIES[mid]
    for dex in (456, 457):
        assert points[dex][130] == (0x6006, 99, 35)
    maps = {mid: cells(raw, mid) for mid in COAST}
    for lane in LANES.values():
        src, dst = lane.start[0], lane.entry[0]
        assert src in [v[2] for v in maps[dst][1]] and dst in [v[2] for v in cells(raw, src)[1]]
    for xy in ((7, 42), (7, 43), (1, 48), (2, 48)):
        assert maps[ROUTE][0][xy][2] == 3, xy
    assert maps[PALLET][0][18, 25][2] == 0
    for mid, (land, water) in {PALLET: (0, 72), ROUTE: (20, 605), WATER: (82, 896)}.items():
        totals = Counter(v[2] for v in maps[mid][0].values())
        assert (totals[1], totals[3]) == (land, water)
    return points, maps


def trip(lane, row, maps=None):
    steps, cut = row["passos"], row["ida"]
    assert steps[0] == [lane.cross, *lane.entry] and steps[-1] == [reverse(lane.cross), *lane.start]
    assert lane.entry[0] == row["mapa"] and row["especie"] in lane.allowed
    assert 1 + len(lane.approach) <= cut < len(steps)
    rounds, tail = divmod(cut - 1 - len(lane.approach), 2 * len(lane.search))
    cycle = lane.search + reverse(lane.search)
    out = lane.approach + cycle * rounds + cycle[:tail]
    back = reverse(lane.approach + cycle[:tail])
    assert "".join(s[0] for s in steps[1:-1]) == out + back
    mid, x, y, mode = lane.entry
    for i, (key, room, xx, yy, actual) in enumerate(steps[1:-1], 2):
        _, dx, dy = KEYS[key]
        x, y = x + dx, y + dy
        assert (room, xx, yy) == (mid, x, y)
        if (mid, x, y) in ((WATER, 16, 8), (WATER, 19, 19), (ROUTE, 9, 34)):
            mode = 8
        if (mid, x, y) in ((WATER, 15, 8), (WATER, 18, 19), (ROUTE, 10, 34)):
            mode = 1
        assert actual == mode, (mid, x, y, actual, mode)
        if maps is not None:
            word, _, trigger = maps[mid][0][x, y]
            assert not word & 0xC00 and (mode == 8) == (trigger == 3)
            if i == cut:
                assert trigger == (3 if row["agua"] else 1)
    assert (mid, x, y, mode) == lane.entry
    assert steps[cut - 1][1:] == [mid, *row["batalha"], 8 if row["agua"] else 1]
    for report in row.get("duelos", []):
        assert report["resultado"] == 1 and report["adversario_por_turno"]
        step = report["passo"]
        assert 1 <= step <= len(steps) and report["sala"] in [
            s[1:] for s in steps[max(0, step - 2) : step]
        ]


def verify(archive, roms=None, manifest=None):
    hashes = json.loads((manifest or MANIFEST).read_bytes())
    with ZipFile(archive) as z:
        assert z.testzip() is None and len(z.namelist()) == len(set(z.namelist()))
        for ed in EDITIONS:

            def read(name):
                return z.read(f"{ed}/{name}")

            seed = (SEEDS / f"24-insignias/{ed.lower()}-24-insignias.sav").read_bytes()
            sha = hashes[ed]["rom_sha256"]
            area = json.loads(read("area.json"))
            rolls = json.loads(read("fases.json"))
            for row in (area, rolls):
                assert row["rom"] == sha and row["save"] == digest(seed)
            points = maps = None
            if roms:
                raw = (roms / path_for(ed)).read_bytes()
                assert digest(raw) == sha, (ed, "Use o par do manifesto da prova")
                points, maps = terrain(raw, area["contagens"])
            menu(area, read, points)
            draws(rolls["mapas"])
            total = 0
            for name, lane in LANES.items():
                data = json.loads(read(f"{name}/viagem.json"))
                assert data["rom"] == sha
                trip(lane, data, maps)
                saved(read(f"{name}/captura.sav"), seed, data)
                frames = {"vizinho", "entrada", "habitat", "encontro", "captura", "continue", "volta"}
                if lane.start[3] != data["passos"][data["ida"] - 1][4]:
                    frames.add("margem")
                assert set(data["imagens"]) == frames
                for tag, expected in data["imagens"].items():
                    frame = read(f"{name}/{tag}.png")
                    assert digest(frame) == expected
                    image(frame)
                total += len(data["passos"])
            print(ed, len(LANES), "capturas,", total, "passos e 11 fichas AREA conferidas.")


def negatives(archive):
    with ZipFile(archive) as z:
        route = json.loads(z.read("Normal/Water-norte/viagem.json"))
        samples = json.loads(z.read("Hard/fases.json"))["mapas"]

    def reject(fn, *args):
        try:
            fn(*args)
        except AssertionError:
            return
        raise AssertionError("Aceitou uma prova alterada")

    lane = LANES["Water-norte"]
    bad = deepcopy(route)
    bad["passos"].pop()
    reject(trip, lane, bad)
    bad = deepcopy(route)
    bad["passos"][len(lane.approach)][4] = 1
    reject(trip, lane, bad)
    bad = deepcopy(route)
    bad["passos"][2][2] += 1
    reject(trip, lane, bad)
    for wrong in ("1373", "403"):
        samples[str(WATER)]["fases"][2]["0"] = {"206": 24, wrong: 24}
        reject(draws, samples)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python sem -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--roms", type=Path)
    parser.add_argument("--arquivo", type=Path, default=ARCHIVE)
    parser.add_argument("--empacotar", type=Path)
    parser.add_argument("--manifesto", type=Path, default=MANIFEST)
    args = parser.parse_args()
    if args.empacotar:
        with ZipFile(args.arquivo, "x", ZIP_DEFLATED, compresslevel=9) as z:
            for ed in EDITIONS:
                for f in sorted((args.empacotar / ed).rglob("*")):
                    if f.is_file() and f.suffix in (".sav", ".png", ".json"):
                        z.write(f, f.relative_to(args.empacotar))
    verify(args.arquivo, args.roms, args.manifesto)
    negatives(args.arquivo)
