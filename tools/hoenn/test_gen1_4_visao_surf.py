"""Regressão das linhas de visão, usando as duas ROMs e a malha física de Surf."""
from collections import defaultdict, deque
from functools import cache
from itertools import combinations
from hashlib import sha256
import csv
import json
from pathlib import Path
from runpy import run_path
from struct import unpack_from, iter_unpack
import sys
from unittest import TestCase

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-visao-surf"
sys.path.insert(0, str(ROOT / "tools/porymap"))
from campanha import Campaign

BUILD = run_path(str(MOD / "montar.py"))
DIR = {"N": (0, -1), "S": (0, 1), "O": (-1, 0), "L": (1, 0)}
# A cobertura deve cortar pelo menos uma travessia entre duas bordas reais.
GUARDS = {1533: "OL", 1531: "OL", 1895: "OL", 1942: "OL", 1884: "SN", 1532: "OL"}
BACKS = set(GUARDS) | {1446, 1922, 1934, 1847, 1545, 1921, 1908}


def flood(water, start):
    seen = set(start) & water
    stack = list(seen)
    while stack:
        x, y = stack.pop()
        for dx, dy in DIR.values():
            v = x + dx, y + dy
            if v in water and v not in seen:
                seen.add(v)
                stack.append(v)
    return seen


def distances(water, starts):
    result = dict.fromkeys(starts, 0)
    queue = deque(starts)
    while queue:
        x, y = queue.popleft()
        for dx, dy in DIR.values():
            pos = x + dx, y + dy
            if pos in water and pos not in result:
                result[pos] = result[x, y] + 1
                queue.append(pos)
    return result


def audit(game):
    """Comparar a visão com todas as rotas mínimas entre saídas recíprocas."""
    keys = {v: k for k, v in game.ids.items()}
    count, _, addr = unpack_from("<III", game.data, 0x1A47D8)
    table = addr - 0x08000000
    blocked = defaultdict(set)
    for mid, y, x1, x2 in iter_unpack("<HBBB", game.data[table:table + 5*count]):
        blocked[divmod(mid, 256)].update((x, y) for x in range(x1, x2))

    @cache
    def field(k):
        desc, raw, *_ = game.layout(game.lids[k])
        w = desc["width"]
        objects = [e for e in game.map(k)["object_events"] if e["type"] == "object"]
        water = {(j % w, j // w) for j, (v,) in enumerate(iter_unpack("<H", raw)) if v >> 10 == 4}
        water -= {(e["x"], e["y"]) for e in objects} | blocked[k]
        return w, desc["height"], water, objects

    def gates(k):
        w, h, water, _ = field(k)
        opposite = {"up": "down", "down": "up", "left": "right", "right": "left"}
        for edge in game.map(k)["connections"] or []:
            d, dest, off = edge["direction"], keys[edge["map"]], edge["offset"]
            if d not in opposite:
                continue
            if not any(b["direction"] == opposite[d] and b["map"] == game.ids[k] and b["offset"] == -off
                       for b in game.map(dest)["connections"] or []):
                continue
            width, height, adjacent, _ = field(dest)
            if d in ("up", "down"):
                y, yy = (0, height-1) if d == "up" else (h-1, 0)
                cells = {(x, y) for x in range(w) if (x-off, yy) in adjacent}
            else:
                x, xx = (0, width-1) if d == "left" else (w-1, 0)
                cells = {(x, y) for y in range(h) if (xx, y-off) in adjacent}
            if cells & water:
                yield dest, cells & water, distances(water, cells & water)

    result = defaultdict(set)
    for k in game.headers:
        group, idx = k
        if not (90 <= group <= 96 and idx < 128 and game.data[0x523280 + (group-90)*128 + idx]):
            continue
        _, _, water, objects = field(k)
        trainers = [e for e in objects if e["trainer_type"] == "TRAINER_TYPE_1"]
        if not trainers:
            continue
        paths = set()
        for (a, _, da), (b, end, db) in combinations(gates(k), 2):
            shortest = min((da[v] for v in end if v in da), default=0)
            if a != b and shortest:
                paths.update(v for v in da.keys() & db.keys() if da[v]+db[v] == shortest)
        for e in trainers:
            script = int(e["script"].split("_")[-1], 16) - 0x08000000
            trainer = unpack_from("<H", game.data, script + 3)[0]
            if e["elevation"] != 1:
                result["beach"].add(trainer)
                continue

            def hits(dx, dy):
                for i in range(1, int(e["trainer_sight_or_berry_tree_id"]) + 1):
                    p = e["x"] + dx*i, e["y"] + dy*i
                    if p not in water:
                        break
                    if p in paths:
                        return True
                return False

            dx, dy = DIR["NSOL"[int(e["movement_type"].split("_")[-1]) - 7]]
            if hits(dx, dy):
                status = "front"
            elif hits(-dx, -dy):
                status = "back"
            elif hits(-dy, dx) or hits(dy, -dx):
                status = "side"
            else:
                status = "off" if paths else "no_through_path"
            result[status].add(trainer)
    return result


class Vision(TestCase):
    def test_swimmers(self):
        with (MOD / "guardas.tsv").open() as f:
            plan = list(csv.DictReader(f, delimiter="\t"))
        self.assertEqual(len(plan), 115)
        self.assertEqual(len({r["id"] for r in plan}), len(plan))
        self.assertTrue(BACKS <= {int(r["id"]) for r in plan})
        vertical = [r for r in plan if 1903 <= int(r["id"]) <= 1966 and r["old_facing"] in "NS"]
        self.assertEqual(len(vertical), 28)
        self.assertTrue(all(r["old_facing"] != r["facing"] for r in vertical))
        meta = json.loads((MOD / "manifest.json").read_bytes())
        self.assertEqual(sha256((MOD / "guardas.tsv").read_bytes()).hexdigest(), meta["guardas_sha256"])
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                rom = rom_at_layer(ROOT, ed, MOD.name)
                base = BUILD["parent"](rom, ed)
                self.assertEqual(BUILD["patch"](base), rom)
                self.assertEqual(BUILD["install"](base, ed), rom)
                self.assertEqual(sha256(rom).hexdigest(), meta[ed]["rom_sha256"])
                game = Campaign(rom)
                previous = audit(Campaign(base))
                current = audit(game)
                self.assertEqual(len(current["front"]), 158)
                self.assertEqual(len(current["beach"]), 36)
                self.assertEqual(previous["back"], BACKS)
                self.assertEqual(current["back"] | current["side"], set())
                self.assertEqual(current["beach"], previous["beach"])
                self.assertEqual(set.union(*current.values()), set.union(*previous.values()))
                keys = {n: k for k, n in game.names.items()}
                for row in plan:
                    self.check_sight(game, keys[row["map"]], row)

    def check_sight(self, game, key, row):
        n = int(row["id"])
        events = game.map(key)["object_events"]
        objects = [e for e in events if e["type"] == "object"]
        obj, = [e for e in objects if e["trainer_type"] == "TRAINER_TYPE_1" and
                unpack_from("<H", game.data, int(e["script"].split("_")[-1], 16) - 0x8000000 + 3)[0] == n]
        x, y = obj["x"], obj["y"]
        r = int(obj["trainer_sight_or_berry_tree_id"])
        self.assertEqual((x, y, r), tuple(int(row[s]) for s in ("x", "y", "range")))
        d = row["facing"]
        self.assertEqual(obj["movement_type"], f'MOVEMENT_TYPE_{"NSOL".index(d)+7}')
        dx, dy = DIR[d]
        self.assertTrue(2 <= r <= (5 if dy else 7))
        desc, raw, *_ = game.layout(game.lids[key])
        w, h = desc["width"], desc["height"]
        water = {(j % w, j // w) for j, (v,) in enumerate(iter_unpack("<H", raw)) if v >> 10 == 4}
        others = {(e["x"], e["y"]) for e in objects if e is not obj}
        water -= others
        self.assertTrue(all((x + i*dx - t*dy, y + i*dy + t*dx) in water
                            for i in range(r + 1) for t in (-1, 0, 1)), row)
        water.remove((x, y))
        near = {(x+a, y+b) for a, b in DIR.values()} & water
        self.assertTrue(near <= flood(water, [min(near)]), row)
        if n in GUARDS:
            edges = {"N": {(j, 0) for j in range(w)}, "S": {(j, h-1) for j in range(w)},
                     "O": {(0, j) for j in range(h)}, "L": {(w-1, j) for j in range(h)}}
            a, b = (edges[s] for s in GUARDS[n])
            view = {(x+i*dx, y+i*dy) for i in range(1, r+1)}
            # Nem todos os blocos de água na borda são saídas. Restringir ao canal.
            channel = flood(water, view)
            self.assertTrue(a & channel and b & channel, row)
            self.assertFalse(flood(water - view, a & channel) & b & channel, row)
