"""Orla de Surf, entrada de Cerulean e saves de antes e depois da montagem."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import unpack_from
from unittest import TestCase
from zipfile import ZipFile
from build_gen1_4_good_rod import map_header, pointer
from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
P = ROOT / "mods/hoenn/gen1-4-praias"
Q = ROOT / "Aqui/alerta-visual-234/ia1/praias"
PACK = run_path(str(P / "montar.py"))
EDITS = run_path(str(P / "oficina.py"))["read"]()


def grid(data, key):
    g, n = map(int, key.split("."))
    layout = pointer(data, map_header(data, 256 * g + n))
    w, h = unpack_from("<II", data, layout)
    start = pointer(data, layout + 12)
    return w, h, unpack_from(f"<{w*h}H", data, start)


class Praias(TestCase):
    def test_pier_and_sand(self):
        self.assertEqual(len(EDITS), 80)
        self.assertEqual(sum(map(len, EDITS.values())), 1404)
        for ed in ("Normal", "Hard"):
            data = rom_at_layer(ROOT, ed, P.name)
            before = PACK["parent"](data, ed)
            self.assertEqual(PACK["install"](before, ed), data)
            self.assertEqual(unpack_from("<I", data, 0x4EF920)[0], 0x0846F401)
            for key, cells in EDITS.items():
                w, h, old = grid(before, key)
                w2, h2, new = grid(data, key)
                self.assertEqual((w, h), (w2, h2))
                delta = {(i % w, i // w, a, b) for i, (a, b) in enumerate(zip(old, new)) if a != b}
                self.assertEqual(delta, set(cells))
                if key != "37.44":
                    for x, y, a, b in cells:
                        self.assertEqual(a >> 10, b >> 10)
                else:
                    self.assertTrue(all(new[10 * w + x] & 0xC00 == 0 for x in range(61, 68)))
                    self.assertEqual(new[13 * w + 66], 0x152B)

    def test_saves(self):
        with ZipFile(Q / "provas.zip") as z:

            def verify(name, digest):
                save = z.read(name + ".sav")
                self.assertEqual(len(save), 131072)
                self.assertEqual(sha256(save).hexdigest(), digest)

            for ed in ("Normal", "Hard"):
                beaches = json.loads(z.read(f"praias/{ed}/praias.json"))
                self.assertEqual(set(beaches), set(EDITS) - {"37.44"})
                for key, info in beaches.items():
                    verify(f"praias/{ed}/{key}", info["save"])
                crossings = json.loads(z.read(f"divisas/{ed}/divisas.json"))
                self.assertEqual(len(crossings), 5)
                for key, info in crossings.items():
                    verify(f"divisas/{ed}/{key}-vizinho", info["origem"])
                    verify(f"divisas/{ed}/{key}-ilha", info["save"])
                port = json.loads(z.read(f"porto/{ed}/retomada.json"))
                self.assertEqual(port["casco"]["posicao"], [65, 13])
                verify(f"porto/{ed}/interior", port.pop("interior"))
                self.assertEqual(set(port), {"casco", "porto", "hoenn", "caverna"})
                for key, info in port.items():
                    verify(f"porto/{ed}/{key}-antigo", info["antes"])
                    verify(f"porto/{ed}/{key}", info["depois"])
