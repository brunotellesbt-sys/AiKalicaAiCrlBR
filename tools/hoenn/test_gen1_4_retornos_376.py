"""Baterias de Surf da base #380 e do primeiro SAVE após a migração do #381."""

from hashlib import sha256
import json
from pathlib import Path
from struct import iter_unpack, unpack_from
from unittest import TestCase
from zipfile import ZipFile

from test_gen1_4_estabilidade_c import PAYLOAD, POCKETS, check, slots

ROOT = Path(__file__).resolve().parents[2]
# (grupo, mapa, x, y) observados antes e depois na travessia original.
CASES = {
    "Rota12": ((90, 53, 0, 0), (90, 53, 8, 0)),
    "Birth": ((95, 11, 0, 0), (95, 11, 8, 0)),
    "Cave06": ((95, 11, 5, 7), (95, 11, 13, 7)),
    "Canal": ((90, 53, 3, 2), (90, 53, 3, 2)),
    "Seven": ((94, 84, 7, 0), (94, 84, 7, 0)),
}


def state(data, expected):
    block = data[PAYLOAD:]
    x, y, group, number = unpack_from("<hhBB", block)
    check((group, number, x, y) == expected, f"posição de retorno {expected}")
    players = [
        unpack_from("<6H", block, off + 12)
        for off in range(0x15F0, 0x15F0 + 16 * 36, 36)
        if block[off] & 1 and block[off + 8] == 255
    ]
    check(len(players) == 1, "jogador ausente ou duplicado")
    check(players[0][2:4] == (x + 7, y + 7), "ator fora da posição salva")
    check(block[564] == 6, "equipe incompleta")
    key = unpack_from("<H", data, 0xB4)[0]
    pockets = [
        [(item, qty ^ key) for item, qty in iter_unpack("<HH", block[start:start + 4 * count]) if item]
        for start, count in POCKETS
    ]
    # Equipe completa, cinco bolsos, flags (incluindo insígnias) e variáveis de história.
    return block[568:1168], pockets, block[0x1E30:0x2198], block[0x2198:0x2398]


def verify_pair(before, after, start, end):
    old = slots(before)[1]
    backup, active = slots(after)
    check(backup == old, "o SAVE não preservou o slot de origem")
    check(state(old[1], start) == state(active[1], end), "progresso alterado no Continue")


def verify_saved_routes(read):
    for name, (start, end) in CASES.items():
        suffix = "-migrado" if name in ("Rota12", "Birth", "Seven") else ""
        verify_pair(read(f"antes/{name}.sav"), read(f"depois/{name}{suffix}.sav"), start, end)


def verify_continue(data):
    # A reserva protege o corpo da rotina, mas a chamada fica em outra região.
    first, second = unpack_from("<HH", data, 0x46E036)
    check(first & 0xF800 == 0xF000 and second & 0xF800 == 0xF800,
          "chamada de Continue ausente")
    distance = ((first & 0x7FF) << 12) | ((second & 0x7FF) << 1)
    check(0x46E03A + distance == 0x4724A0, "Continue desviou da migração das costas")


class Retornos(TestCase):
    def test_corners_and_pages(self):
        folder = ROOT / "Aqui/apoio-a-retornos-376"
        meta = json.loads((ROOT / "mods/hoenn/gen1-4-vistas-376/manifest.json").read_bytes())
        pages = {Path(r["url"]).name: r for r in json.loads((folder / "pages.json").read_bytes())}
        routes = {
            "Rota12-7-0": ((90, 53, 7, 0), (90, 53, 15, 0), (90, 40, 16, 9)),
            "Birth-7-0": ((95, 11, 7, 0), (95, 11, 15, 0), (94, 95, 8, 25)),
            "Cave06-0-7": ((95, 11, 0, 7), (95, 11, 8, 7), (95, 26, 25, 0)),
            "Birth-1-6": ((95, 11, 1, 6), (95, 11, 1, 6), (95, 11, 2, 6)),
            "Canal-0-1": ((90, 53, 0, 1), (90, 53, 0, 1), (90, 53, 1, 1)),
        }
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed), ZipFile(folder / f"{ed}.zip") as z:
                self.assertIsNone(z.testzip())
                report = json.loads(z.read("resultado.json"))
                self.assertEqual(report["base"], meta[ed]["parent_sha256"])
                self.assertEqual(report["rom"], meta[ed]["rom_sha256"])
                web = pages[f"Pokemon-Journey-Gen1-4-{ed}.gba"]
                self.assertEqual((web["sha256"], web["manifest"]), (report["rom"],) * 2)
                for lid, old, new, south in [("1171", 40, 72, 0), ("1632", 60, 108, 6)]:
                    grid = report["grade"][lid]
                    self.assertEqual((grid["antigas"], grid["atuais"]), (old, new))
                    wanted = [[x, 0, x + 8] for x in range(8)] + [[x, 7, x + 8] for x in range(south)]
                    self.assertEqual(grid["realocadas"], wanted)
                self.assertEqual(len(report["campo"]), len(routes))
                for label, row in zip(routes, report["campo"]):
                    start, end, adjacent = routes[label]
                    files = [z.read(f"{label}/{stage}.sav") for stage in ("antes", "depois")]
                    verify_pair(*files, start, end)
                    for stage, raw in zip(("antes", "depois"), files):
                        self.assertEqual(sha256(raw).hexdigest(), row[stage])
                    visits = row["passos"]
                    self.assertTrue(all(p[-1] == 0 and p[-2] > 0 for p in visits))
                    expected = [CASES[row["origem"]][0], start, start, end, end]
                    if label == "Canal-0-1":
                        self.assertEqual(visits[5][0], "N")
                        expected.append(end)
                    self.assertEqual([tuple(p[1:5]) for p in visits], expected + [adjacent, end])

    def test_reject_disconnected_hook(self):
        data = bytearray((ROOT / "roms/Pokemon-Journey-Gen1-4-Normal.gba").read_bytes())
        data[0x46E038] ^= 1
        with self.assertRaisesRegex(AssertionError, "desviou"):
            verify_continue(data)

    def test_reject_wrong_save_and_unmoved_actor(self):
        with ZipFile(ROOT / "Aqui/vistas-376/Normal.zip") as z:
            start, end = CASES["Birth"]
            with self.assertRaisesRegex(AssertionError, "slot de origem"):
                verify_pair(z.read("antes/Birth.sav"), z.read("depois/Birth.sav"), start, end)
            data = bytearray(slots(z.read("depois/Birth-migrado.sav"))[1][1])
            data[PAYLOAD + 0x15F0 + 16] = 7  # ator ainda sobre o recife em x=0
            with self.assertRaisesRegex(AssertionError, "ator fora"):
                state(data, end)
