"""Regressões locais de portos e divisas. A CI do Porymap não inclui os BPS antigos."""

from dataclasses import replace
from unittest import TestCase

from divisas_tiles import Link, View, compare, open_rim, relative, water_shift
from migrar import ARCHIVE, ROOT, common, pair
from padroes import Grid, KANTO, KANTO_SEA, HOENN, PALLET, check
from revisar_tiles import analyze, load_comparison

SEA, BLOCKED, REEF = 0x112B, 0x152B, 0x1643


def grid(w, cells, primary=KANTO, secondary=0):
    return Grid(w, len(cells) // w, tuple(cells), primary, secondary, primary != HOENN)


def issues(g, rect=None, art=None):
    return check(g, rect or (0, 0, g.width - 1, g.height - 1), art)[0]


class HarborTests(TestCase):
    def test_borda_de_ponte_precisa_de_duas_pontas_e_piso(self):
        row = [0x11CE, BLOCKED, BLOCKED, 0x15CE]
        base = [0x31C6] * 4
        self.assertEqual(issues(grid(4, base + row)), {"ponte": {(1, 1), (2, 1)}})
        self.assertEqual(issues(grid(4, base + row), (1, 1, 1, 1)), {"ponte": {(1, 1)}})
        for cells in (
            base + [0x11CE, SEA, SEA, 0x15CE],
            base + [0x11CE, BLOCKED, BLOCKED, SEA],
            base + [0x11CE, 0x15CE, 0x15CE, 0x15CE],
            [0x31C6, SEA, 0x31C6, 0x31C6] + row,
        ):
            self.assertNotIn("ponte", issues(grid(4, cells)))
        self.assertNotIn("ponte", issues(grid(4, base + row, HOENN)))

    def test_meia_pedra_e_duas_bases_validas(self):
        def rocks(a, b):
            return issues(grid(2, [a, 0x513, b, 0x51B]))

        self.assertEqual(rocks(SEA, SEA), {"pedra": {(1, 0), (1, 1)}})
        self.assertFalse(rocks(0x510, 0x518))
        self.assertFalse(rocks(0x612, 0x61A))
        self.assertFalse(issues(grid(1, [0x513, 0x51B])))

    def test_rodape_so_na_fachada_e_banco_corretos(self):
        class Art:
            def attr(self, mid):
                return 0

            def words(self, mid):
                return (0, mid, 0, mid, 0, 0, 0, 0)

        g = grid(1, [0x2F6, 0x2F9], secondary=PALLET)
        self.assertEqual(issues(g, art=Art()), {"rodape": {(0, 1)}})
        self.assertFalse(issues(replace(g, secondary=0), art=Art()))
        self.assertFalse(issues(replace(g, cells=(SEA, 0x2F9)), art=Art()))

    def test_paleta_igual_ou_arte_distinta(self):
        class Art:
            def __init__(self, word, color):
                self.word, self.color = word, color

            def words(self, mid):
                return (self.word,) * 8

            def attr(self, mid):
                return 0x15

            def image(self, mid):
                return self

            def tobytes(self):
                return bytes([self.color])

        a = Art(0x41C6, 1)
        self.assertTrue(water_shift(a, Art(0x61C6, 2), 0x1D9))
        self.assertFalse(water_shift(a, Art(0x61C6, 1), 0x1D9))
        self.assertFalse(water_shift(a, Art(0x61C7, 2), 0x1D9))
        self.assertFalse(water_shift(a, Art(0x61C6, 2), 0x243))


class EdgeTests(TestCase):
    def setUp(self):
        class Bank:
            identity = "test"
            limits = (640, 640, 152)

            def contains(self, mid):
                return mid < 0x318

            def attr(self, mid):
                return 0

        bank = Bank()
        rim = b"\x43\x16" * 4
        self.source = View(
            (1, 1),
            grid(5, [SEA] * 10, KANTO_SEA),
            bank,
            (Link((1, 2), "down", 1, 3, 2),),
            rim,
            (),
        )
        self.camera = View(
            (1, 2),
            grid(3, [REEF, SEA, REEF] * 2, KANTO_SEA),
            bank,
            (Link((1, 1), "up", -1, 5, 2),),
            rim,
            (),
        )

    def test_canal_livre_e_prolongamento(self):
        area = (0, 1, 4, 1)
        hits = compare(self.source, self.camera, area, set())[0]
        self.assertEqual(hits, {"prolongamento": {(0, 1), (4, 1)}})
        self.assertFalse(compare(self.source, self.camera, area, {(-1, 0), (3, 0)})[0])
        third = Link((1, 3), "left", 0, 3, 2)
        side = replace(self.camera, links=self.camera.links + (third,))
        self.assertEqual(
            compare(self.source, side, area, set())[0], {"prolongamento": {(4, 1)}}
        )

    def test_borda_declarada_preserva_a_conexao_e_a_pedra(self):
        self.assertFalse(open_rim(self.source, (0, 1, 4, 1)))
        open_map = replace(self.source, border=b"\xd9\x01" * 4)
        self.assertEqual(open_rim(open_map, (0, 1, 4, 1)), {(0, 1), (4, 1)})
        interior = replace(open_map, grid=grid(5, [SEA] * 15, KANTO_SEA))
        with self.assertRaisesRegex(ValueError, "borda"):
            open_rim(interior, (1, 1, 1, 1))

    def test_sobreposicao_do_barco_e_banco_curto(self):
        extra = Link((1, 3), "left", -1, 3, 1)
        b = replace(self.camera, links=self.camera.links + (extra,))
        g = replace(
            self.source.grid, cells=(SEA,) * 5 + (0x318, 0x318, 0x317, SEA, SEA)
        )
        a = replace(self.source, grid=g, boats=((0, 1),))
        hits, _, meta = compare(a, b, (0, 1, 3, 1), set())
        self.assertEqual(hits, {"barco": {(0, 1)}, "banco": {(1, 1)}})
        self.assertEqual(meta["sobrepostas"], [(0, 1)])
        self.assertNotIn(
            "barco", compare(replace(a, boats=()), b, (0, 1, 3, 1), set())[0]
        )
        self.assertNotIn("barco", compare(a, self.camera, (0, 1, 3, 1), set())[0])

    def test_erros_de_conexao(self):
        for links in [(), self.camera.links * 2, (Link((1, 1), "up", -3, 5, 2),)]:
            with self.assertRaises(ValueError):
                relative(self.source, replace(self.camera, links=links))
        with self.assertRaises(ValueError):
            compare(self.source, self.camera, (0, 0, 0, 0), set(), via=self.source)

    def test_camera_indireta_em_roms_e_projeto(self):
        games = common(pair(ROOT / "roms"))
        g, art, info, changes, ctx = load_comparison(
            games, (37, 16), (93, 0), (92, 90), ARCHIVE
        )
        self.assertFalse(changes)
        area = (0, 16, 4, 19)
        report = analyze(g, art, area, info, changes, [], comparison=ctx)
        self.assertEqual(report["camera"]["deslocamento"], (19, -20))
        self.assertEqual(report["camera"]["alcance"], 20)
        self.assertFalse(report["alertas"])
        with self.assertRaises(ValueError):
            compare(ctx[0], ctx[1], (0, 0, 3, 3), ctx[2], ctx[3])
