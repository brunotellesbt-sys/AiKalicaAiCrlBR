"""Conferir o cadastro de Surf, os nomes exibidos e as referências dos NPCs."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import unpack_from
import sys
from unittest import TestCase

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
LAYER = ROOT / "mods/hoenn/gen1-4-rotas-surf"
PROOFS = ROOT / "Aqui/ia5-camaras-e-treino/rotas-surf"
sys.path.insert(0, str(ROOT / "tools/porymap"))
from campanha import Campaign

BUILD = run_path(str(LAYER / "montar.py"))
encoded = BUILD["encoded"]


def pointer(data, offset):
    return unpack_from("<I", data, offset)[0] - BUILD["BASE"]


class Surf(TestCase):
    def test_rotas(self):
        for edition in ("Normal", "Hard"):
            with self.subTest(edition=edition):
                raw = rom_at_layer(ROOT, edition, LAYER.name)
                old = BUILD["parent"](raw, edition)
                self.assertEqual(BUILD["install"](old, edition), raw)
                game = Campaign(raw)
                numbers = BUILD["routes"]()
                self.check_connections(game, numbers)
                self.check_names(raw, old, game, numbers)
                self.check_dialogue(raw, game, numbers)
                self.check_play(raw, edition)

    def check_connections(self, game, numbers):
        ids = {v: k for k, v in game.ids.items()}
        links = {
            k: {ids[j["map"]] for j in game.map(k)["connections"] or []}
            for k, name in game.names.items()
            if name.startswith(
                (
                    "JourneyAtlasSea",
                    "JourneyAtlasScene",
                    "JourneyAtlasDive",
                    "JourneyAtlasCave",
                )
            )
            or name == "JourneyCeladonChannel"
        }
        self.assertEqual(set(numbers), {k for k in links if links[k]})
        self.assertEqual(len(numbers), 499)
        self.assertEqual(set(numbers.values()), set(range(26, 97)))
        for n in range(26, 97):
            group = {k for k in numbers if numbers[k] == n}
            pending = [min(group)]
            seen = set()
            while pending:
                key = pending.pop()
                seen.add(key)
                pending.extend((links[key] & group) - seen)
            self.assertEqual(seen, group, n)
        dive = [k for k in numbers if "Dive" in game.names[k]]
        self.assertEqual(len(dive), 5)
        for k in dive:
            self.assertEqual({numbers[j] for j in links[k]}, {numbers[k]})

    def check_names(self, raw, old, game, numbers):
        points = BUILD["points"](raw)
        selected = BUILD["atlas"](old, numbers, game)
        self.assertEqual(len(selected), 766)
        for key, header in game.headers.items():
            self.assertEqual(
                raw[header + 26], old[header + 26] | (8 if key in numbers else 0), key
            )
        for (g, n), route in numbers.items():
            self.assertEqual(raw[BUILD["INDEX"] + (g - 90) * 128 + n], route)
        cursor = {}
        for key, (addr, x, y) in points.items():
            cursor.setdefault((x, y), key)
            self.assertEqual(raw[addr : addr + 8], old[addr : addr + 8])
            if key in selected:
                self.assertTrue(
                    raw.startswith(
                        encoded(f"ROUTE {selected[key]}"), pointer(raw, addr + 8)
                    ),
                    key,
                )
            else:
                self.assertEqual(raw[addr + 8 : addr + 12], old[addr + 8 : addr + 12])
                p = pointer(old, addr + 8)
                self.assertTrue(raw.startswith(old[p : old.index(255, p) + 1], p))
        # Um marcador antigo pode vir antes do atual na mesma posição.
        # O primeiro nome sob o cursor precisa identificar a rota correta.
        reachable = set()
        for key, route in numbers.items():
            front = cursor[points[key][1:]]
            if front in selected:
                self.assertEqual(selected[front], route)
                reachable.add(route)
        self.assertEqual(reachable, set(range(26, 97)))

    def check_dialogue(self, raw, game, numbers):
        counts = Counter()
        for k, n in numbers.items():
            for obj in game.map(k)["object_events"]:
                if obj.get("trainer_type") != "TRAINER_TYPE_1":
                    continue
                s = int(obj["script"].split("_")[-1], 16) - BUILD["BASE"]
                if not raw.startswith(b"\x5c\x04\x00", s):
                    continue
                for off in (5, 43):
                    p = pointer(raw, s + off)
                    if BUILD["TEXT"] <= p < BUILD["LIMIT"]:
                        self.assertIn(
                            encoded(f"ROUTE {n}")[:-1], raw[p : raw.index(255, p)]
                        )
                        counts[off] += 1
        self.assertEqual(counts, {5: 5, 43: 105})
        for addr, words in [
            (0x4E67A8, "ROTA 26"),
            (0x4E65E8, "ROTA 26"),
            (0x4E66E0, "ROTA 26"),
            (0x4E674C, "ROTA 26"),
            (0x3EC0F8, "ROUTE 28"),
            (0x3EC0F8, "ROUTE 29"),
            (0x3E1DD3, "ROUTES 36, 37 and 38"),
            (0x3F1BF6, "ROUTE 56"),
        ]:
            self.assertIn(encoded(words)[:-1], raw[addr : raw.index(255, addr)])

    def check_play(self, raw, edition):
        path = PROOFS / edition
        visit = json.loads((path / "visita.json").read_text())
        self.assertEqual(visit["rom"], sha256(raw).hexdigest())
        self.assertEqual(
            [(row[0], row[-1]) for row in visit["avisos"]],
            [("entrada-26", True), ("mesma-rota-38", False), ("entrada-56", True)],
        )
        for place, n, mid in [
            ("canal", 26, 0x6009),
            ("petalburg", 38, 0x5E10),
            ("three", 56, 0x5A42),
        ]:
            for scale in ("1x", "2x"):
                _, _, i, name = visit["atlas"][f"{place}-atlas-{scale}"]
                addr = BUILD["POINTS"] + 12 * i
                self.assertEqual(name, f"ROUTE {n}")
                # A posição do jogador varia ao longo da rota. O Atlas
                # seleciona o mapa atual, mesmo longe do ponto central.
                self.assertEqual(unpack_from("<H", raw, addr)[0], mid)
                self.assertTrue(raw.startswith(encoded(name), pointer(raw, addr + 8)))
        for name, digest in visit["telas"].items():
            self.assertEqual(
                sha256((path / f"{name}.png").read_bytes()).hexdigest(), digest
            )
