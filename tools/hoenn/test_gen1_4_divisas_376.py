"""Cobertura por divisa, com a ROM original das provas e sem emulador na CI."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import unpack_from
from unittest import TestCase
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
FOLDER = ROOT / "Aqui/divisas-376"
LAYER = "gen1-4-vistas-376"
META = json.loads((ROOT / "mods/hoenn" / LAYER / "manifest.json").read_bytes())
INDEX = run_path(str(FOLDER / "inventario.py"))
RETURN = {"L": "O", "S": "N", "O": "L", "N": "S"}


def validate_steps(entry, steps, reverse=False, count=30):
    """Exigir o mesmo contato nos dois sentidos, inclusive após Continue."""
    if len(steps) != count + 1:
        raise ValueError("Número de travessias")
    start, end = (r["position"] for r in steps[:2])
    a, b = (end, start) if reverse else (start, end)
    if a[:2] != entry["origin"] or b[:2] != entry["target"] or a[2:] + b[2:] not in entry["choices"]:
        raise ValueError("Contato fora da divisa")
    d = entry["direction"]
    if reverse:
        d = RETURN[d]
    for i, r in enumerate(steps):
        if r["position"] != (end if i % 2 else start):
            raise ValueError("Posição de retorno")
        if i and (r["action"] != (d if i % 2 else RETURN[d]) or r["frame"] <= steps[i-1]["frame"]):
            raise ValueError("Sequência de controles")
        if not r["field"] or not r["control"] or r["surf"] != (entry["mode"] == "Surf"):
            raise ValueError("Estado do jogador")
        if r["pending"] or r["used"] + r["free"] + r["headers"] != 0x1C500:
            raise ValueError("Memória pendente ou incompleta")
    for side in (steps[1::2], steps[2::2]):
        for field in ("free", "largest"):
            if any(r[field] < side[1][field] for r in side[2:]):
                raise ValueError("Queda de memória livre ao retornar")


class Borders(TestCase):
    def test_reject_incomplete_and_corrupt_runs(self):
        key = "Scene064-L-Scene062"
        with ZipFile(FOLDER / "Normal.zip") as z:
            log = z.read(key + ".json")
        entry = {"origin": [93, 70], "target": [93, 39], "choices": [[38, 7, 0, 23]],
                 "mode": "Surf", "direction": "L"}
        with self.assertRaises(ValueError):
            validate_steps(entry, json.loads(log)["steps"][:-1])
        for field, value in (("pending", 1), ("largest", 0), ("control", False),
                             ("surf", False), ("position", [93, 70, 37, 7])):
            with self.subTest(field=field):
                steps = json.loads(log)["steps"]
                validate_steps(entry, steps)
                steps[-1][field] = value
                with self.assertRaises(ValueError):
                    validate_steps(entry, steps)

    def test_southern_contact_retains_memory_alert(self):
        # A bateria adicional usa outro contato. A Hard deve continuar
        # reprovando no critério estrito sobre as amostras históricas.
        entry = {"origin": [0, 27], "target": [0, 26], "choices": [[39, 47, 0, 67]],
                 "mode": "terra", "direction": "L"}
        for ed in ("Normal", "Hard"):
            log = json.loads((FOLDER / "sul-112" / (ed + ".json")).read_bytes())
            self.assertEqual(log["rom"], META[ed]["rom_sha256"])
            # O registro de falha contém também a conferência inicial do warp.
            steps = [log["steps"][0]] + [s for s in log["steps"] if s["action"] != "setup"]
            self.assertEqual({s["free"] for s in steps[1::2]}, {103032, 103248})
            self.assertEqual({s["free"] for s in steps[2::2]}, {103248})
            if ed == "Hard":
                with self.assertRaisesRegex(ValueError, "Queda de memória livre"):
                    validate_steps(entry, steps)
            else:
                validate_steps(entry, steps)

    def test_inventory_and_mgba(self):
        for edition in ("Normal", "Hard"):
            data = rom_at_layer(ROOT, edition, LAYER)
            digest = sha256(data).hexdigest()
            self.assertEqual(digest, META[edition]["rom_sha256"])
            rows = INDEX["inventory"](data)
            self.assertEqual(INDEX["table"](rows), (FOLDER/"divisas.tsv").read_text(encoding="utf8"))
            self.assertEqual(Counter(e["mode"] for e in rows.values()),
                             {"Surf": 239, "terra": 29, "fechada": 14, "Dive": 7})
            with ZipFile(FOLDER / (edition + ".zip")) as z:
                expected = {k+".json" for k, e in rows.items() if e["choices"]}
                self.assertEqual({k for k in z.namelist() if k.endswith(".json")}, expected)
                self.assertEqual(len(set(z.namelist())), len(z.namelist()))
                for name, entry in rows.items():
                    if not entry["choices"]:
                        continue
                    with self.subTest(edition=edition, pair=name):
                        log = json.loads(z.read(name+".json"))
                        self.assertEqual((log["rom"], log["name"]), (digest, name))
                        reverse = name in ("Route119-S-Route118", "SlateportCity-L-Route134")
                        validate_steps(entry, log["steps"], reverse)
                        captures = [0, 1, 2, 30]
                        if "Scene064" in name:
                            save = z.read(name+".sav")
                            self.assertEqual(len(save), 131072)
                            self.assertEqual(sha256(save).hexdigest(), log["save"])
                            after = log["continue"]
                            self.assertEqual(after[0]["position"], log["steps"][-1]["position"])
                            self.assertGreater(after[0]["frame"], log["steps"][-1]["frame"])
                            validate_steps(entry, after, count=2)
                            captures.append("continue")
                        for i in captures:
                            png = z.read(f"{name}-{i}.png")
                            self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
                            self.assertEqual(unpack_from(">II", png, 16), (240, 160))
