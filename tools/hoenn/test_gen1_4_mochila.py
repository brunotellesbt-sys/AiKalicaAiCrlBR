"""Confere a camada e lê os cinco bolsos diretamente das baterias de mGBA."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import iter_unpack, unpack_from
from unittest import TestCase, main
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer
from test_gen1_4_estabilidade_c import PAYLOAD, POCKETS, slots

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-mochila"
BUILD = run_path(str(MOD / "montar.py"))
META = json.loads((MOD / "manifest.json").read_bytes())


def inventory(raw):
    data = slots(raw)[1][1]
    block = data[PAYLOAD:]
    key = unpack_from("<H", data, 0xB4)[0]
    pockets = [[(i, n ^ key) for i, n in iter_unpack("<HH", block[start:start+size*4]) if i]
               for start, size in POCKETS]
    return unpack_from("<H", block, 0x2198 + 2*0xFE)[0], pockets


class BagTest(TestCase):
    def test_release(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                rom = rom_at_layer(ROOT, ed, MOD.name)
                prev = rom_at_layer(ROOT, ed, "gen1-4-cameras-376")
                self.assertEqual(BUILD["parent"](rom, ed), prev)
                self.assertEqual(BUILD["install"](prev, ed), rom)
                start = BUILD["CODE"]
                code = rom[start:start+META["bytes"]]
                self.assertEqual(sha256(code).hexdigest(), META["codigo_sha256"])
                self.assertEqual(rom[0x8937B0:0x8937B0+48*876], prev[0x8937B0:0x8937B0+48*876])
                with ZipFile(ROOT / f"Aqui/estabilidade-c/{ed}.zip") as seed:
                    digest = sha256(seed.read("prisao/dezoito.sav")).hexdigest()
                with ZipFile(ROOT / f"Aqui/mochila/{ed}.zip") as z:
                    for tag, source, received in (("antes", prev, [1, 1, 0, 0, 1]), ("depois", rom, [0]*5)):
                        record = json.loads(z.read(tag + "/resultado.json"))
                        self.assertEqual(record["rom"], sha256(source).hexdigest())
                        self.assertEqual(record["origem"], digest)
                        self.assertEqual(record["recebidos"], received)
                        for picture in ("limite", "entrega"):
                            self.assertEqual(unpack_from(">II", z.read(f"{tag}/{picture}.png"), 16), (240, 160))
                        stage, bags = inventory(z.read(tag + "/premios.sav"))
                        self.assertEqual(stage, 4 if tag == "antes" else 7)
                        self.assertEqual(sum(q for i, q in bags[0] if i == 28), 620*999)
                        self.assertEqual(sorted((i, q) for p in bags for i, q in p if i != 28),
                                         [] if stage == 4 else [(401, 1), (402, 1), (403, 1)])
                    expected = [{} for _ in POCKETS]
                    for i in range(1, 876):
                        if unpack_from("<I", rom, 0x8937B0 + i*48)[0]:
                            expected[rom[0x8937BA + i*48] >> 3][i] = 999
                    self.assertEqual(list(map(len, expected)), [596, 28, 104, 68, 75])
                    for save in ("todos", "retirada"):
                        if save == "retirada":
                            expected[0].update({28: 997, 29: 1})
                        _, bags = inventory(z.read(f"depois/{save}.sav"))
                        for bag, want in zip(bags, expected):
                            self.assertEqual(len(bag), len(want))
                            self.assertEqual(dict(bag), want)


if __name__ == "__main__":
    main()
