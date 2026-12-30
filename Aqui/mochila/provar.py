"""Prova em mGBA. Só as condições de partida são montadas em RAM."""
from argparse import ArgumentParser
from ctypes import CDLL, c_uint32, c_void_p
from hashlib import sha256
import json
from pathlib import Path
from struct import unpack_from
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "Aqui/provas-ia2-gen1-4/crise-sootopolis"),
                str(ROOT / "mods/hoenn/gen1-4-dewford-ivs")]
from recrutas import Rescue
from seguir import FIELD
from test_services import Services
from test_counter import POCKETS

ADD, CHECK, REMOVE = 0x816869C, 0x8167F60, 0x8168868
ORBS = (401, 402, 403)


class Bag(Services):
    def prepare(self, pockets):
        key = self.c.read16(self.c.read32(0x30052D0) + 0xB4)
        for p in range(5):
            addr = self.c.read32(POCKETS + p * 8)
            size = len(self.slots(p))
            rows = pockets.get(p, [])
            assert len(rows) <= size
            for j, (item, n) in enumerate(rows + [(0, 0)] * (size - len(rows))):
                self.c.write32(addr + 4*j, item | ((n ^ key) << 16))

    def totals(self):
        counts = {}
        for p in range(5):
            for item, n in self.slots(p):
                if item:
                    counts[item] = counts.get(item, 0) + n
        return counts

    def menu(self, name):
        self.open_bag()
        self.run.press(0, 120, 0)
        self.run.photo(name)


def exercise(g, rom, new):
    b = Bag(g)
    items = [[i for i in range(1, 876) if rom[0x8937BA + i*48] >> 3 == p
              and unpack_from("<I", rom, 0x8937B0 + i*48)[0]] for p in range(5)]
    assert list(map(len, items)) == [596, 28, 104, 68, 75]
    b.prepare({p: [(ids[0], 998)] for p, ids in enumerate(items)})
    received = []
    for ids in items:
        i = ids[0]
        if new:
            assert not b.native(CHECK, i, 2) and not b.native(ADD, i, 2)
        assert b.native(CHECK, i, 1) and b.native(ADD, i, 1)
        assert b.native(CHECK, i, 1) == (not new)
        received.append(b.native(ADD, i, 1))
    assert received == ([0]*5 if new else [1, 1, 0, 0, 1])
    b.menu("limite")
    b.close()
    assert b.totals() == {ids[0]: 999 + received[p] for p, ids in enumerate(items)}

    # Reprodução da falha em Cyrus com todas as posições ocupadas.
    g.path((64, 23))
    assert g.position() == (15, 11)
    b.prepare({0: [(28, 999)]*620})
    assert b.native(CHECK, ORBS[0], 1) == new
    g.c.write16(g.c.read32(0x030052CC) + 0x2198 + 2*0xFE, 4)
    g.press(64, 1, 18)
    g.press(1, wait=140)
    for i in range(55):
        if i == 6:
            g.photo("entrega")
        if g.unlocked():
            break
        g.press(1, wait=68)
    assert g.unlocked() and g.var(0x40FE) == (7 if new else 4)
    expected = {28: 620*999}
    if new:
        expected.update(dict.fromkeys(ORBS, 1))
    assert b.totals() == expected
    g.step(128)
    g.checkpoint("premios")
    g.press(0, 120, 0)
    assert b.totals() == expected
    if new:
        # O saldo anterior não cresce, inclusive quando repartido em várias pilhas.
        assert not b.native(ADD, 28, 1)
        b.prepare({0: [(28, 600), (28, 398)]})
        assert not b.native(ADD, 28, 2) and b.native(ADD, 28, 1)
        assert not b.native(CHECK, 28, 1) and not b.native(ADD, 28, 1)
        assert b.totals() == {28: 999}

        # Adicionar cada tipo a partir do zero, sem inserir linhas manualmente.
        b.prepare({})
        expected = {}
        for ids in items:
            for i in ids:
                assert b.native(ADD, i, 999), i
                expected[i] = 999
        assert b.totals() == expected
        b.menu("catalogo")
        b.close()
        g.checkpoint("todos")
        g.press(0, 120, 0)
        assert b.totals() == expected
        for ids in items:
            i = ids[0]
            assert not b.native(ADD, i, 1)
            assert b.native(REMOVE, i, 1)
            assert b.native(CHECK, i, 1) and not b.native(CHECK, i, 2)
            assert b.native(ADD, i, 1)
            assert b.totals() == expected
        b.menu("antes-descarte")
        for button in (1, 128, 1, 64, 1, 1, 1):
            b.key(button)
        g.photo("descarte")
        b.close()
        expected[28] -= 2
        assert b.totals() == expected
        assert not b.native(REMOVE, 28, 998)
        assert b.native(REMOVE, 29, 999)
        del expected[29]
        assert b.totals() == expected
        assert b.native(ADD, 29, 1)
        expected[29] = 1
        g.checkpoint("retirada")
        g.press(0, 120, 0)
        assert b.totals() == expected

        g.warp((0, 22), 1, 16)
        b.prepare({0: [(65, 998)]})
        g.c.write32(g.c.read32(0x030052CC) + 0x490, 950000 ^ g.c.read32(g.c.read32(0x030052D0) + 0xB4))
        assert b.fetch()[0] == 65
        b.key(1, 4)
        assert b.balance() == 940000 and b.totals() == {65: 999}
        b.key(1, 4)
        g.photo("loja")
        b.close()
        assert b.balance() == 940000 and b.totals() == {65: 999}
    return dict(rom=sha256(rom).hexdigest(), recebidos=received, controles=g.inputs)


def run(ed, lib, before, after, dest):
    core = CDLL(str(lib.resolve()))
    core.read32.restype = c_uint32
    core.image.restype = c_void_p
    with ZipFile(ROOT / f"Aqui/estabilidade-c/{ed}.zip") as z:
        seed = z.read("prisao/dezoito.sav")
    dest.mkdir(exist_ok=True, parents=True)
    with ZipFile(dest / (ed + ".zip"), "w", ZIP_DEFLATED, compresslevel=9) as archive:
        for tag, base in (("antes", before), ("depois", after)):
            with TemporaryDirectory() as tmp:
                d = Path(tmp)
                rom = base / f"Pokemon-Journey-Gen1-4-{ed}.gba"
                (d / "inicio.sav").write_bytes(seed)
                g = Rescue(core, rom, d / "inicio.sav", d, FIELD)
                g.inputs, g.steps, g.meta, g.output = [], [], {}, d
                try:
                    g.fast_text()
                    result = exercise(g, rom.read_bytes(), tag == "depois")
                finally:
                    core.stop()
                result["origem"] = sha256(seed).hexdigest()
                archive.writestr(tag + "/resultado.json", json.dumps(result, indent=1) + "\n")
                for path in sorted(d.iterdir()):
                    if path.suffix in (".png", ".sav") and path.name not in ("inicio.sav", "loaded.sav"):
                        archive.write(path, tag + "/" + path.name)
                print(ed, tag, result["rom"], flush=True)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("edition", choices=("Normal", "Hard"))
    for name in ("bridge", "before", "after", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    run(args.edition, args.bridge, args.before, args.after, args.output)
