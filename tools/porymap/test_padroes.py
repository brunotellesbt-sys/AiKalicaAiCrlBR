"""Regressões das reclamações e limites da triagem, sem entrar em mapas."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from migrar import ARCHIVE, ROOT, pair
from padroes import (
    HOENN,
    KANTO,
    METEOR,
    PALLET,
    ROCK_H,
    ROCK_K,
    VERMILION,
    Grid,
    check,
    example,
    matches,
)
from PIL import Image
from revisar_tiles import analyze, load, save_report

SEA, BLOCKED, REEF = 0x112B, 0x152B, 0x1643


def grid(width, cells, secondary=0, primary=KANTO):
    return Grid(
        width, len(cells) // width, tuple(cells), primary, secondary, primary == KANTO
    )


def issues(data, art=None, rect=None):
    return check(data, rect or (0, 0, data.width - 1, data.height - 1), art)[0]


class CoastPatterns(TestCase):
    def test_rochas_distintas_bancos_e_divisas(self):
        for primary, secondary, rock in [(KANTO, 0, ROCK_K), (HOENN, METEOR, ROCK_H)]:
            whole = [x | 0x1400 for x in rock]
            self.assertFalse(issues(grid(2, whole, secondary, primary)))
            whole[-1] = SEA
            broken = grid(2, whole, secondary, primary)
            self.assertEqual(len(issues(broken)["rocha"]), 4)
            self.assertEqual(issues(broken, rect=(1, 0, 1, 0)), {"rocha": {(1, 0)}})
            self.assertEqual(
                issues(grid(1, whole[:1], secondary, primary)), {"divisa": {(0, 0)}}
            )
        self.assertFalse(issues(grid(2, whole, 0, HOENN)))
        self.assertFalse(issues(grid(2, whole, METEOR, KANTO)))

    def test_recifes_e_bocas(self):
        self.assertFalse(issues(grid(3, [REEF, SEA, REEF])))
        self.assertEqual(issues(grid(3, [REEF, BLOCKED, REEF])), {"curva": {(1, 0)}})
        self.assertEqual(
            issues(grid(2, [REEF, REEF, REEF, REEF]))["pilha"],
            {(0, 0), (1, 0), (0, 1), (1, 1)},
        )
        self.assertEqual(issues(grid(1, [0x1243])), {"passagem": {(0, 0)}})
        self.assertFalse(issues(grid(1, [REEF])))
        self.assertFalse(issues(grid(1, [0x1243], primary=HOENN)))
        self.assertIn("curva", issues(grid(3, [0x15F9, 0x1570, 0x15F9], primary=HOENN)))

    def test_grama_altura_e_colisao(self):
        self.assertEqual(set(issues(grid(2, [8, SEA]))), {"margem", "altura"})
        self.assertEqual(set(issues(grid(2, [0x3008, SEA]))), {"margem"})
        self.assertFalse(issues(grid(3, [0x3008, 0x1128, SEA])))
        self.assertEqual(
            issues(grid(3, [0x3008, 0x1528, SEA])), {"desembarque": {(1, 0)}}
        )
        self.assertFalse(issues(grid(3, [0x3408, 0x1528, SEA])))

    def test_portos_289_308_e_314(self):
        self.assertIn("tablado", issues(grid(1, [0xF305], PALLET)))
        self.assertFalse(issues(grid(1, [0x32DA], PALLET)))
        self.assertFalse(issues(grid(1, [0xF305], VERMILION)))
        self.assertIn("farol", issues(grid(2, [SEA, 0x697, SEA, 0x69F], VERMILION)))
        self.assertFalse(issues(grid(2, [REEF, 0x697, SEA, 0x69F], VERMILION)))
        edge = [0x152C, 0x302, 0x5C1, 0x303, 0x152A]
        self.assertEqual(
            issues(grid(5, edge + [BLOCKED] * 5, VERMILION)), {"ponta": {(2, 0)}}
        )
        self.assertFalse(issues(grid(5, edge + [x | 0x400 for x in edge], VERMILION)))

    def test_praia_303_e_308(self):
        self.assertEqual(
            issues(grid(2, [0x300D, 0x3115, 0x3115, SEA])), {"moita": {(0, 0)}}
        )
        beach = [0x3115] * 16
        beach[5:7] = [0x31EB, 0x31EA]
        beach[9:11] = [0x31E9, 0x31E8]
        self.assertEqual(
            issues(grid(4, beach)), {"areia": {(1, 1), (2, 1), (1, 2), (2, 2)}}
        )
        beach[1] = 0x3008
        self.assertFalse(issues(grid(4, beach)))

        class Art:
            def attr(self, mid):
                return 0x17

            def words(self, mid):
                return (0x4DAC, 0, 0, 0, 0, 0, 0, 0)

        self.assertEqual(
            issues(grid(2, [SEA, 0x3115, 0x3115, 0x3115]), Art()), {"espuma": {(1, 1)}}
        )
        self.assertFalse(issues(grid(2, [SEA, SEA, 0x3115, 0x3115]), Art()))

    def test_tres_versoes_da_mata_308_310_311(self):
        def forest(top, bottom):
            return issues(grid(2, [SEA, SEA, top, top + 1, bottom, bottom + 1]))

        self.assertEqual(set(forest(0x40E, 0x414)), {"copa", "tronco"})
        self.assertEqual(set(forest(0x50A, 0x414)), {"flutuante"})
        self.assertFalse(forest(0x40E, 0x41E))
        self.assertFalse(forest(0x50A, 0x41E))

    def test_exemplo_fisico_e_grafico(self):
        area = (0, 0, 1, 0)
        old = grid(2, [SEA, BLOCKED])
        new = grid(2, [SEA, SEA])
        visual = example(old, area, "same", "motivo", "PR")
        physical = example(old, area, "same", "motivo", "PR", True)
        self.assertEqual(matches(new, area, "same", visual), {(0, 0), (1, 0)})
        self.assertFalse(matches(new, area, "same", physical))
        self.assertFalse(matches(old, (0, 0, 0, 0), "same", physical))
        with self.assertRaises(ValueError):
            matches(old, area, "changed", visual)
        for invalid in [
            {"blocos": [1024, 0]},
            {"motivo": ""},
            {"largura": -1},
            {"altura": True},
            {"fisico": 1},
        ]:
            with self.assertRaises(ValueError):
                matches(old, area, "same", visual | invalid)
        for rect in [(1, 0, 0, 0), (-1, 0, 0, 0), (0, 0, 2, 0), (0, 0, 0, 0)]:
            with self.assertRaises(ValueError):
                example(old, rect, "same", "motivo", "PR")

    def test_saida_declarada_312_e_313(self):
        class Art:
            def attr(self, mid):
                return 0x22000415 if mid == 0x12B else 0

            def words(self, mid):
                return (0,) * 8

        data = grid(4, [SEA, BLOCKED, 0x312B, 0x10FA])

        def run(lane):
            return analyze(data, Art(), (0, 0, 3, 0), {}, [], [], [lane])["alertas"]

        self.assertFalse(run((0, 0, 0, 0)))
        self.assertEqual(run((0, 0, 3, 0))[0]["casas"], [(1, 0), (2, 0), (3, 0)])
        for lane in [(0, 0, 1, 1), (0, 0, 4, 0), (2, 0, 1, 0)]:
            with self.assertRaises(ValueError):
                run(lane)

    def test_carga_porymap_e_relatorio_isolado(self):
        # O checkout da CI do editor inclui apenas o projeto e as duas ROMs.
        area = (10, 5, 18, 16)
        actual, art, info, changes = load(pair(ROOT / "roms"), (37, 13), ARCHIVE)
        self.assertFalse(changes)
        self.assertEqual(info["grade"], info["grade_rom"])
        self.assertEqual(art.image(0x12B).size, (16, 16))
        self.assertEqual(len(art.words(0x12B)), 8)
        cells = list(actual.cells)
        positions = {(12, 7), (13, 7), (14, 7), (15, 14)} | {
            (14, y) for y in range(8, 15)
        }
        for x, y in positions:
            cells[x + y * actual.width] |= 0x400
        old = grid(actual.width, cells, actual.secondary, actual.primary)
        self.assertEqual(issues(old, art, area)["desembarque"], positions)
        self.assertNotIn("desembarque", issues(actual, art, area))
        stamp = example(old, (14, 14, 15, 14), art.identity, "</script>", "teste", True)
        result = analyze(old, art, area, info, [], [stamp])
        with TemporaryDirectory() as tmp:
            dest = Path(tmp) / "report"
            save_report(dest, result, art)
            self.assertNotIn('"</script>"', (dest / "index.html").read_text())
            self.assertIn(
                "exemplo-1",
                json.loads((dest / "diagnostico.json").read_bytes())["verificacoes"],
            )
            with Image.open(dest / "grade.png") as im:
                self.assertEqual(im.size, (144, 192))
            with self.assertRaises(FileExistsError):
                save_report(dest, result, art)
