"""Regressão da Torre Miragem, dos pares de Dive e das pontas da triagem v12."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from struct import unpack_from
from unittest import TestCase
from zipfile import ZipFile

from PIL import Image

from test_gen1_4_estabilidade_c import check, slots
from test_gen1_4_retornos_376 import state
from test_gen1_4_vistas_376 import Campaign, META, MOD, grid, rom_at_layer
from atlas_journey import read

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "Aqui/apoio-a-fechamento-376"
PILOT = ROOT / "Aqui/provas-gen1-4/ia3/pilotos"
ED = ("Normal", "Hard")
# IDs do banco 0. Destino, casas permanentes, estados de chuva anormal.
PAIRS = {
    20: (55, 0, (9, 10)), 39: (50, 178, ()), 40: (56, 0, (11, 12)),
    41: (51, 1349, ()), 42: (52, 1030, (13, 14)), 43: (53, 491, ()),
    44: (54, 0, (15, 16)),
}
# ID da antiga ponta, cor em 1×, quatro subpixels em 2× e destino atual.
TIPS = {
    "23,97": ((94, 30), 2, "2222", [94, 30, 30, 4]),
    "57,101": ((95, 99), 2, "3322", [0, 24, 39, 37]),
    "91,98": ((94, 48), 2, "2222", [0, 47, 61, 39]),
    "96,99": ((95, 96), 1, "1111", None),
    "114,85": ((95, 86), 2, "2222", [95, 86, 4, 14]),
    "141,39": ((95, 34), 2, "2222", [37, 45, 23, 124]),
    "157,69": ((92, 24), 2, "2222", [37, 15, 12, 39]),
    "168,106": ((94, 91), 2, "2282", [94, 91, 4, 22]),
    "169,43": ((90, 25), 15, "ffff", [37, 13, 10, 23]),
}


def field(row, pos, surf):
    check(row["control"] and row["field"] and not row["pending"], "controle ou buffer")
    check(row["position"] == pos and row["surf"] == surf, "posição ou Surf")
    check(row["free"] + row["used"] + row["headers"] == 0x1C500, "total da memória")


def tower_phase(row):
    """Só reconhecer o efeito se mapa, flag, tarefa, ponteiro e anel concordarem."""
    east = row["position"] == [0, 26, 0, 67]
    field(row, [0, 26, 0, 67] if east else [0, 27, 39, 47], False)
    active = east and row["flag"]
    blocks = row["blocks"]
    addr = 0x0201960C
    used, free = [], []
    for size, busy in blocks:
        if busy and size == 200:
            check(row["ptr"] == addr + 16, "ponteiro do efeito")
        (used if busy else free).append(size)
        addr += size + 16
    check((sum(used), sum(free), max(free), len(blocks) * 16) ==
          tuple(row[k] for k in ("used", "free", "largest", "headers")), "anel e amostra divergem")
    base = [2048] * 4 + [3456]
    if active:
        check(row["size"] == 200 and row["tasks"] == [row["task"]]
              and 0 <= row["task"] < 16, "tarefa da torre")
        check(used[:5] == base and sorted(used[5:]) == [200, 960] and free == [103032],
              "alocação adicional na 111")
    else:
        check(not row["ptr"] and not row["tasks"] and used == base + [960], "efeito retido")
        # Se o aviso da rota veio depois da torre, os 200 bytes já estão
        # livres mas o cabeçalho só se funde ao restante quando o aviso sai.
        check(free in ([103248], [200, 103032]), "memória não recuperada")
    return active


def dive_cells(game, source, dest, count, states):
    def addr(offset):
        return unpack_from("<I", game.data, offset)[0] - 0x08000000

    def tiles(n):
        lid = game.lids[0, n]
        tables = [addr(addr(game.layouts[lid] + k) + 16) for k in (16, 20)]
        return {(x, y): (t, game.data[tables[(t >> 9) & 1] + 2 * (t & 511)])
                for y, row in enumerate(grid(game, lid)) for x, t in enumerate(row)}

    surface, bottom = tiles(source), tiles(dest)
    cells = {0: {p for p, (t, b) in surface.items()
                 if not t & 0xC00 and b in (0x11, 0x12, 0x14)}}
    check(len(cells[0]) == count, "quantidade de casas permanentes")
    for weather in states:
        cells[weather] = set()
        # Doze setmetatile do OnLoad e um return em cada lista do #381.
        start = 0x38E655 + (weather - 9) * 109
        for i in range(12):
            op, x, y, tile, collision = unpack_from("<BHHHH", game.data, start + 9 * i)
            check(op == 0xA2 and tile in (0x14E, 0x14F) and not collision, "abertura climática")
            check((x, y) in surface and bottom[x, y][0] == 0x3216, "piso da abertura")
            cells[weather].add((x, y))
        check(len(cells[weather]) == 12, "casa temporária duplicada")
    all_cells = set().union(*cells.values())
    check(len(all_cells) == count + 12 * len(states), "aberturas sobrepostas")
    for p in all_cells:
        tile, behavior = bottom[p]
        check(not tile & 0xC00 and behavior not in (0x19, 0x2A, 0x6C), f"sem retorno em {p}")
    return cells


class Fechamento(TestCase):
    def report(self, archive, name, pictures):
        result = json.loads(archive.read(name + "/campo.json"))
        self.assertEqual(result["rom"], META[self.ed]["rom_sha256"])
        self.assertEqual(result["seed"], sha256(self.seed).hexdigest())
        self.assertFalse(result["allocation_errors"])
        self.assertGreater(result["min_free"], 0)
        for label in pictures:
            with Image.open(BytesIO(archive.read(f"{name}/{label}.png"))) as img:
                self.assertEqual(img.size, (240, 160))
                img.verify()
        return result

    def setUp(self):
        self.seeds = ROOT / "Aqui/provas-ia2-gen1-4/24-insignias"

    def editions(self):
        for self.ed in ED:
            self.seed = (self.seeds / f"{self.ed.lower()}-24-insignias.sav").read_bytes()
            with ZipFile(HERE / f"{self.ed}.zip") as archive:
                yield archive, Campaign(rom_at_layer(ROOT, self.ed, MOD.name))

    def test_tower(self):
        for archive, game in self.editions():
            self.assertEqual(unpack_from("<H", game.data, 0x199F2A)[0], 0x20C8)
            self.assertEqual(unpack_from("<I", game.data, 0x199F5C)[0], 0x02035BD4)
            self.assertEqual(unpack_from("<I", game.data, 0x199F6C)[0], 0x081995F1)
            layouts = set()
            for name in ("torre", "torre-espera"):
                data = self.report(archive, name, ("112", "ativa", "inativa"))
                rows = data["rows"]
                self.assertEqual(len(rows), 30)
                for i, row in enumerate(rows):
                    self.assertEqual(row["action"], "LO"[i % 2])
                    self.assertEqual(row["position"][1], 27 if i % 2 else 26)
                    if tower_phase(row):
                        layouts.add(row["ptr"])
                for r in (data["start"], data["end"]):
                    field(r, [0, 27, 39, 47], False)
                    self.assertEqual((r["free"], r["largest"], r["headers"]), (104224, 104224, 96))
                self.assertFalse(data["end"]["ptr"] or data["end"]["tasks"])
                self.assertEqual(data["end"]["frame"] - rows[-1]["frame"], 360)
            self.assertEqual(layouts, {0x0201C3EC, 0x0201C7BC})

    def test_reject_retained_block_and_wrong_task(self):
        with ZipFile(HERE / "Hard.zip") as archive:
            rows = json.loads(archive.read("torre/campo.json"))["rows"]
        active = next(r for r in rows if r["ptr"])
        for changes in (dict(position=[0, 27, 39, 47]), dict(tasks=[]), dict(ptr=0), dict(flag=False)):
            with self.assertRaises(AssertionError):
                tower_phase(dict(active, **changes))

    def test_dive(self):
        for archive, game in self.editions():
            links = {(key, c["direction"], c["offset"], c["map"]) for key in game.headers
                     for c in game.map(key)["connections"] or [] if c["direction"] in ("dive", "emerge")}
            self.assertEqual(links, {((0, a), d, 0, game.ids[0, b])
                                     for src, (dst, _, _) in PAIRS.items()
                                     for a, d, b in ((src, "dive", dst), (dst, "emerge", src))})
            old = slots(self.seed)[1]
            for src, (dst, count, states) in PAIRS.items():
                cells = dive_cells(game, src, dst, count, states)
                for condition, points in cells.items():
                    if not points:
                        continue
                    name = f"{src + 85}-{condition}"
                    data = self.report(archive, name, ("superficie", "fundo", "volta", "continue", "retorno"))
                    a, b, weather, x, y, rounds = data["case"]
                    self.assertEqual((a, b, weather), (src, dst, condition))
                    self.assertIn((x, y), points)
                    self.assertEqual(rounds, 15 if condition == (0 if count else states[0]) else 1)
                    maps = [src] + [dst, src] * rounds + [dst, dst, src]
                    for row, n in zip(data["rows"], maps, strict=True):
                        field(row, [0, n, x, y], n == src)
                        self.assertEqual((row["weather"], row["mode"]), (weather, 8 if n == src else 16))
                        self.assertEqual((row["free"], row["largest"]), (104224, 104224))
                    raw = archive.read(name + "/fundo.sav")
                    self.assertEqual(sha256(raw).hexdigest(), data["save"])
                    backup, active = slots(raw)
                    self.assertEqual(backup, old)
                    _, pockets, _, variables = state(active[1], (0, dst, x, y))
                    self.assertEqual(unpack_from("<H", variables, 2 * 0x37)[0], weather)
                    self.assertEqual(pockets, [[tuple(i) for i in p] for p in data["progress"]["bag"]])
                    self.assertEqual(data["progress"]["badges"], [255] * 3)

    def test_tips(self):
        with (PILOT / "triagem.tsv").open(encoding="utf-8") as src:
            self.assertEqual({r[1] for r in (s.rstrip().split("\t") for s in src)
                              if r[-1] == "revisar em campo"}, set(TIPS))
        for archive, game in self.editions():
            one, two = read(game.data, 1), read(game.data, 2)
            old = json.loads((PILOT / f"pontas/{self.ed}/pontas.json").read_bytes())["tips"]
            for point, (key, color, zoom, dest) in TIPS.items():
                self.assertEqual(old[point]["center"][0], game.names[key])
                x, y = map(int, point.split(","))
                self.assertEqual(one[224 * y + x], color)
                self.assertEqual("".join(format(two[(2*y+j)*448 + 2*x+i], "x")
                                         for j in range(2) for i in range(2)), zoom)
                if dest is None:
                    self.assertFalse(game.map(key)["connections"])
                    self.assertFalse(any(c["map"] == game.ids[key] for a in game.headers
                                         for c in game.map(a)["connections"] or []))
                    continue
                data = self.report(archive, point, ("partida", "ponta", "volta"))
                steps = data["rows"]
                mid = len(steps) // 2
                self.assertEqual(data["point"], point)
                self.assertEqual(steps[mid]["position"], dest)
                self.assertEqual(steps[mid]["position"] == steps[mid-1]["position"],
                                 point in ("23,97", "114,85", "168,106"))
                for i, (a, b) in enumerate(zip(steps, steps[1:]), 1):
                    start, end = a["position"], b["position"]
                    if start[:2] == end[:2]:
                        dist = sum(abs(u-v) for u, v in zip(start[2:], end[2:]))
                        self.assertEqual(dist, 0 if i == mid and len(steps) % 2 == 0 else 1)
                    else:
                        self.assertIn(game.ids[tuple(end[:2])], [link["map"] for link in
                                      game.map(tuple(start[:2]))["connections"] or []])
                if point in ("23,97", "114,85", "168,106"):
                    _, _, u, v = dest
                    layout = grid(game, game.lids[key])
                    if point == "23,97":
                        u += 1
                    else:
                        v += 1
                    self.assertIn(layout[v][u], (0x15F9, 0x1643))
                self.assertIn(list(key), [r["position"][:2] for r in steps])
                self.assertEqual([r["position"] for r in steps], [r["position"] for r in reversed(steps)])
                for r in steps:
                    field(r, r["position"], True)
                self.assertEqual(steps[-1]["free"], steps[0]["free"])
