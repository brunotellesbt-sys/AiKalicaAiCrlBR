"""Famílias selvagens das rotas de superfície. A campanha sorteia uma raiz por posição."""

import csv
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import Struct, unpack_from
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-praias"
POOL = Struct("<HBB24H")
HAB = Struct("<HH22H")
POINT = Struct("<HHBBBB")
POOLS = (0x8CABBC, 0x8E1DA0)
HABITATS = (0x8AA19C, 0x8B058C)
AREA = (0x90495C, 0x9098B4)
STAGES = 0x8EF034
LIMITS = {0: ("grama", 4, 6), 1: ("surf", 3, 5), 3: ("pesca", 2, 3)}


def locations():
    names = {}
    with (ROOT / "tools/porymap/mapas.tsv").open() as f:
        for item in csv.DictReader(f, delimiter="\t"):
            names[int(item["grupo"]) * 256 + int(item["numero"])] = item["mapa"]
    return names


def parse():
    names = locations()
    plan = {}
    with (HERE / "rotas.tsv").open() as f:
        for row in csv.DictReader(f, delimiter="\t"):
            g, n = map(int, row["mapa"].split("."))
            key = g * 256 + n
            if key in plan or names[key] != row["nome"]:
                raise ValueError(row["mapa"])
            pools = {}
            for area, (label, low, high) in LIMITS.items():
                if row[label] == "-":
                    continue
                entries = [tuple(map(int, v.split(":"))) for v in row[label].split()]
                weights = dict(entries)
                if not (
                    low <= len(weights) == len(entries) <= high
                    and sum(weights.values()) == 100
                    and all(p > 0 and p % 5 == 0 for p in weights.values())
                ):
                    raise ValueError((key, label, entries))
                pools[area] = [root for root, p in entries for _ in range(p // 5)]
            plan[key] = pools
    return plan


def rows(data, span, record):
    return record.iter_unpack(data[slice(*span)])


def owner(data, key):
    group, n = divmod(key, 256)
    if group > 96:
        return key
    addr, count = unpack_from("<IH", data, 0x89F628 + 8 * group)
    if addr and n < count:
        (dest,) = unpack_from("<H", data, addr - 0x8000000 + n * 2)
        if dest:
            return dest - 1
    return key


REGIONAL = frozenset(
    [
        956,
        957,
        958,
        959,
        960,
        961,
        962,
        965,
        966,
        967,
        968,
        969,
        974,
        975,
        976,
        977,
        978,
        979,
        980,
        981,
        985,
        986,
        987,
        988,
        993,
        994,
        995,
        996,
        998,
        1402,
        1403,
        1404,
        1405,
    ]
)


def stages(data, root):
    base, *values = unpack_from("<H3Bx24H", data, STAGES + 56 * root)
    if not 0 < root <= 493 or base != root:
        raise ValueError(root)
    levels = []
    for i, count in enumerate(values[:3]):
        if not 1 <= count <= 8:
            raise ValueError((root, count))
        levels.append(
            {n for n in values[3 + 8 * i : 3 + 8 * i + count] if 0 < n <= 493 or n in REGIONAL}
        )
    if not levels[0]:
        raise ValueError(root)
    return levels


def update_area(data, out, groups):
    # A tela comporta um número limitado de pontos. Conservar pontos de
    # eventos e as coordenadas reconhecidas pelo Atlas. Reaproveitar, apenas
    # nas ROMs 493, entradas ocultas da tabela de outra geração.
    used = set()
    coords = defaultdict(list)
    free = []
    dormant = []
    for i, (s, mid, x, y, fixed, cap) in enumerate(rows(data, AREA, POINT)):
        pos = AREA[0] + i * POINT.size
        if fixed:
            continue
        if cap == 9:
            dormant.append(pos)
            continue
        if cap != 4 or not s:
            continue
        k = owner(data, mid)
        if k not in groups:
            continue
        if (mid, x, y) not in coords[k]:
            coords[k].append((mid, x, y))
        if s not in groups[k]:
            free.append(pos)
            POINT.pack_into(out, pos, 0, 0, 0, 0, 0, 0)
        else:
            used.add((k, s))
    slots = iter(free + dormant)
    # Dar prioridade às espécies que mudaram de lugar, depois a cada rota
    # numerada e a cada caminho de Sevii antes dos trechos de mar compartilhados.
    present = {s for s, _, _, _, _, cap in rows(out, AREA, POINT) if cap in (0, 4)}
    pending = sorted(
        (s in present, k >> 8 not in (0, 37), k, s)
        for k in coords
        for s in groups[k]
        if s <= 493 and (k, s) not in used
    )
    for _, _, k, s in pending:
        pos = next(slots, None)
        if pos is None:
            break
        mid, x, y = coords[k][0]
        POINT.pack_into(out, pos, s, mid, x, y, 0, 4)

    def visible(raw):
        return {s for s, _, _, _, _, cap in rows(raw, AREA, POINT) if 0 < s <= 493 and cap in (0, 4)}

    if visible(data) - visible(out):
        raise ValueError(("AREA", visible(data) - visible(out)))


def prepare(data, ed):
    if sha256(data).hexdigest() != json.loads((BASE / "manifest.json").read_bytes())[ed]["rom_sha256"]:
        raise ValueError("Confira o par de praias")
    out = bytearray(data)
    plan = parse()
    known = set()
    aquatic = set()
    before = set()
    todo = {(m, a) for m, pools in plan.items() for a in pools}
    groups = defaultdict(set)
    for i, (mid, area, n, *ids) in enumerate(rows(data, POOLS, POOL)):
        if not n or area not in LIMITS:
            continue
        before.update(ids[:n])
        if area in (1, 3):
            aquatic.update(ids[:n])
        if mid not in plan:
            known.update(ids[:n])
            continue
        todo.remove((mid, area))
        pool = plan[mid][area]
        known.update(pool)
        for root in set(pool):
            groups[mid].update(set.union(*stages(data, root)))
        POOL.pack_into(
            out, POOLS[0] + i * POOL.size, mid, area, len(pool), *pool, *([0] * (24 - len(pool)))
        )
    if todo or known != before:
        raise ValueError((todo, known ^ before))
    for mid, pools in plan.items():
        for area in (1, 3):
            if set(pools.get(area, [])) - aquatic:
                raise ValueError((mid, area))
    done = set()
    for i, (mid, n, *ids) in enumerate(rows(data, HABITATS, HAB)):
        if mid not in groups:
            continue
        members = sorted(groups[mid])
        if not 1 <= len(members) <= 22 or mid in done:
            raise ValueError((mid, len(members)))
        HAB.pack_into(
            out, HABITATS[0] + i * HAB.size, mid, len(members), *members, *([0] * (22 - len(members)))
        )
        done.add(mid)
    if done != set(plan):
        raise ValueError(done ^ set(plan))
    update_area(data, out, groups)
    return bytes(out)


def transform(source, edition, inverse):
    info = json.loads((HERE / "manifest.json").read_bytes())[edition]
    name = edition + ("-volta" if inverse else "")
    patch = (HERE / (name + ".bps")).read_bytes()
    src, dst = ("rom", "parent") if inverse else ("parent", "rom")
    for data, key in [(source, src), (patch, name)]:
        if sha256(data).hexdigest() != info[key + "_sha256"]:
            raise ValueError(f"Origem divergente em {edition}, {key}")
    out = run_path(str(ROOT / "tools/unova/bps.py"))["apply"](patch, source)
    if sha256(out).hexdigest() != info[dst + "_sha256"]:
        raise ValueError(f"Resultado divergente em {edition}")
    return out


def install(data, edition):
    return transform(data, edition, False)


def parent(data, edition):
    return transform(data, edition, True)


def build(base, out):
    from tempfile import TemporaryDirectory

    sys.path.insert(0, str(ROOT / "tools/porymap"))
    import migrar

    pair = migrar.pair(base)
    final = {ed: prepare(raw, ed) for ed, raw in pair.items()}
    with TemporaryDirectory() as tmp:
        folder = Path(tmp) / "campanha"
        migrar.export(folder, final)
        migrar.save_pair(out, pair, final, {"journey/sJourneyGeneration4Pools.json"}, folder)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
