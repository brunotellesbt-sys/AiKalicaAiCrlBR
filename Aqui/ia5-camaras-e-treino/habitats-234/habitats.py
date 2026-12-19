"""Read the compiled encounter pools, stages, passable triggers and AREA of the two Gen 1–4 ROMs."""

from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import struct
from trechos import LANES, LUNAR, TARGETS, CONTROLS, PRIMARY

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REGISTRY = ROOT / "Aqui/provas-gen1-4/ia3/fechamento/registro.tsv"
EDITIONS = ("Normal", "Hard")
AREA = slice(0x90495C, 0x9098B4)
POOLS = slice(0x8CABBC, 0x8E1DA0)
HABITATS = slice(0x8AA19C, 0x8B058C)
# Coordinates in the report, plus both sides of adjacent banks and the waterfall.
PROBES = {
    13: [(17, 19), (2, 24)],
    19: [(38, 15)],
    30: [(10, 40), (7, 42), (7, 43)],
    29: [(0, 16), (12, 12), (12, 13)],
    0x2500: [(17, 25), (18, 25), (13, 26), (13, 27)],
    0x2508: [(7, 15), (7, 16)],
    0x251C: [(11, 43), (13, 44)],
    0x251E: [(19, 36), (20, 36), (19, 57), (20, 57), (16, 86), (20, 86), (8, 112), (11, 118)],
    0x4C11: [(13, 42)],
    0x2505: [(22, 32)],
    1: [(26, 14)],
    0x252E: [(28, 6)],
    0x5703: [(22, 52)],
    0x250A: [(24, 16)],
}


# O #248 usava a faixa horizontal sob o cais. Com piso, os sete
# pontos de Surf ficam no canal, na vertical, sem alterar as provas antigas.
PALLET_CANAL = [(10, y) for y in range(23, 30)]


def digest(data):
    return sha256(data).hexdigest()


def path_for(ed):
    return Path(f"Pokemon-Journey-Gen1-4-{ed}.gba")


def numbers(mid):
    return f"{mid >> 8}.{mid & 255}"


def markers(raw):
    return [
        (s, m, x, y, f)
        for s, m, x, y, f, cap in struct.iter_unpack("<HHBBBB", raw[AREA])
        if 1 <= s <= 493 and cap in (0, 4)
    ]


def cells(raw, mid):
    def ptr(offset):
        v = struct.unpack_from("<I", raw, offset)[0] - 0x8000000
        assert 0 <= v < len(raw), (mid, hex(offset))
        return v

    header = ptr(ptr(0x1516C90 + 4 * (mid >> 8)) + 4 * (mid & 255))
    layout = ptr(header)
    w, h = struct.unpack_from("<II", raw, layout)
    assert 0 < w < 1024 and 0 < h < 1024
    grid = ptr(layout + 12)
    frlg = raw[layout + 24]
    assert frlg in (0, 1)
    split, size = (640, 4) if frlg else (512, 2)
    banks = [ptr(ptr(layout + 16 + 4 * i) + 16) for i in (0, 1)]
    links = []
    if struct.unpack_from("<I", raw, header + 12)[0]:
        c = ptr(header + 12)
        count = struct.unpack_from("<I", raw, c)[0]
        for i in range(count):
            direction, shift, g, n = struct.unpack_from("<IiBB", raw, ptr(c + 4) + i * 12)
            links.append([direction, shift, (g << 8) | n])
    tiles = {}
    for y in range(h):
        for x in range(w):
            word = struct.unpack_from("<H", raw, grid + 2 * (w * y + x))[0]
            tile = word & 1023
            offset = banks[tile >= split] + size * (tile if tile < split else tile - split)
            behavior = raw[offset]
            flags = raw[0xA8AAF4 + behavior] & 3
            # Candidate cells only. A battle and a walk back require an emulator.
            trigger = flags if not word & 0xC00 and flags in (1, 3) else 0
            tiles[x, y] = (word, behavior, trigger)
    return tiles, links


def family(raw, root):
    sid, *data = struct.unpack_from("<H3Bx24H", raw, 0x8EF034 + 56 * root)
    assert sid == root
    stages = []
    for n, count in enumerate(data[:3]):
        stage = data[3 + 8 * n : 3 + 8 * n + count]
        assert 1 <= count <= 8 and all(1 <= s <= 493 for s in stage)
        stages.append(stage)
    return stages


def summarize(raw, lunar=False):
    assert len(raw) == 0x2000000
    with REGISTRY.open() as f:
        names = {
            int(r["grupo"]) * 256 + int(r["numero"]): r["mapa"] for r in csv.DictReader(f, delimiter="\t")
        }
    targets = [0x6006] if lunar else PRIMARY
    owners = {0x6006: 0x4C12} if lunar else {}
    points = markers(raw)
    pools = defaultdict(dict)
    for mid, kind, count, *slots in struct.iter_unpack("<HBB24H", raw[POOLS]):
        if kind not in (0, 1, 3) or not count:
            continue
        assert count <= 24 and str(kind) not in pools[mid]
        pools[mid][str(kind)] = slots[:count]
    habitats = {mid: sorted(s[:count]) for mid, count, *s in struct.iter_unpack("<HH22H", raw[HABITATS])}
    details = {}
    for mid in targets:
        owner = owners.get(mid, mid)
        terrain, links = cells(raw, mid)
        triggers = Counter(v[2] for v in terrain.values())
        rows = [list(row) for row in points if row[1] == mid]
        hp = habitats.get(owner, [])
        focus = PROBES.get(mid, [])
        if mid == 0x2500 and terrain[18, 25][0] == 0x32DA:
            focus = focus + PALLET_CANAL
        if lunar:
            focus = [(34, 42)]
        relevant = LUNAR if lunar else LANES
        for lane, wet, x, y, end in relevant.values():
            if mid == lane:
                focus = focus + [(j, y) for j in range(x, end + 1)]
        details[str(mid)] = dict(
            nome=names.get(mid, numbers(mid)) if not lunar else "Moon-Dream v13",
            dono=owner,
            terra=triggers[1],
            agua=triggers[3],
            vizinhos=links,
            amostra=[[x, y, *terrain[x, y]] for x, y in sorted(set(focus))],
            pontos=rows,
            habitat=hp,
            metodos=pools[owner],
        )
    roots = {
        root
        for i in (targets if lunar else TARGETS)
        for group in details[str(i)]["metodos"].values()
        for root in group
    }
    return dict(
        mapas=details,
        familias={str(r): family(raw, r) for r in sorted(roots)},
        contagens=[sum(r[0] == i for r in points) for i in range(1, 494)],
        area=digest(raw[AREA]),
        encontros=digest(raw[POOLS]),
        habitats=digest(raw[HABITATS]),
        especiais=[list(row) for row in points if row[0] in (488, 491, 492)],
    )


def eligible(data, row, kind, phase):
    stages = ((0,), (0, 1), (1, 2))[phase]
    return {
        s for root in row["metodos"][str(kind)] for idx in stages for s in data["familias"][str(root)][idx]
    }


def validate(data, lunar=False):
    lanes = LUNAR if lunar else LANES
    for mid in (0x6006,) if lunar else TARGETS:
        row = data["mapas"][str(mid)]
        assert row["metodos"].get("1") == row["metodos"].get("3") and row["agua"] > 0, (mid, "água")
        if mid == 0x2505:
            # Vermilion has data for grass but no grass and no land marker.
            assert not row["terra"], "Vermilion ganhou grama. Reavaliar a AREA antes de liberar."
        else:
            assert bool(row["terra"]) == ("0" in row["metodos"]), (mid, "terra")
        unique = set()
        shown = set()
        for kind in row["metodos"]:
            for phase in range(3):
                allowed = eligible(data, row, kind, phase)
                assert all(1 <= n <= 493 for n in allowed)
                unique.update(allowed)
                if kind != "0" or row["terra"]:
                    shown.update(allowed)
        assert sorted(unique) == row["habitat"], (mid, "habitat")
        assert (
            len(row["pontos"]) == len(shown)
            and {s for s, m, x, y, f in row["pontos"] if m == mid and not f} == shown
        ), (mid, "AREA")
    for name, (mid, water, x, y, end) in lanes.items():
        sample = {(a, b): trigger for a, b, word, bh, trigger in data["mapas"][str(mid)]["amostra"]}
        points = [(j, y) for j in range(x, end + 1)]
        if mid == 0x2500 and PALLET_CANAL[0] in sample:
            blocks = {(a, b): word for a, b, word, _, _ in data["mapas"][str(mid)]["amostra"]}
            assert blocks[18, 25] == 0x32DA and sample[18, 25] == 0, "piso de Pallet"
            # O #293 restaurou a água diante da passarela. Conferir também a
            # faixa horizontal inteira para rejeitar um corte no meio do cais.
            if blocks[10, 25] == 0x1304:
                assert all(blocks[p] == 0x1300 and sample[p] == 3 for p in points), "água do cais de Pallet"
            else:
                assert blocks[10, 25] == 0x112C, "margem antiga de Pallet"
                assert all(blocks[p] == 0x3001 and sample[p] == 0 for p in points), "gramado de Pallet"
            points = PALLET_CANAL
        assert all(sample.get(p) == (3 if water else 1) for p in points), (name, "corredor")
    if not lunar:
        for mid in CONTROLS:
            row = data["mapas"][str(mid)]
            assert not row["metodos"] and not row["pontos"]
