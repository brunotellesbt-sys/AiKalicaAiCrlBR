"""Testes independentes do emulador para os arquivos do aviso #385."""

import json
from collections import Counter
from copy import deepcopy
from unittest import TestCase, main
from zipfile import ZipFile

from consolidar import (
    EDITIONS,
    HERE,
    ROOT,
    LAYER,
    Campaign,
    check_old,
    check_route104,
    edition,
    index,
    network,
    render,
    rom_at_layer,
    validate_fixed,
)


class TestMapas(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = {ed: edition(ed) for ed in EDITIONS}
        cls.cart = Campaign(rom_at_layer(ROOT, "Normal", LAYER))
        cls.maps, cls.incoming, cls.outgoing = network(cls.cart)

    def test_planilha(self):
        self.assertEqual(render(*self.results.values()), (HERE / "mapas.tsv").read_bytes())
        for result in self.results.values():
            self.assertEqual(
                Counter(r["lote"] for r in result.values()), {2: 144, 3: 90, 4: 166, 5: 105, 6: 166}
            )
            self.assertEqual(
                Counter(r["prova"] for r in result.values()),
                {"porta": 491, "dirigido": 37, "anterior": 131, "Continue": 7, "estrutura": 5},
            )
            self.assertEqual(len({r["id"] for r in result.values()}), 671)

    def test_rejeita_duplicado_e_ausente(self):
        row = {"map_id": "MAP_CONTEST_HALL"}
        with self.assertRaises(AssertionError):
            index([row, row], "map_id")
        with self.assertRaises(AssertionError):
            index([row], "map_id", {"MAP_CONTEST_HALL", "MAP_ROUTE104_PROTOTYPE"})

    def test_rejeita_edicoes_trocadas_no_mesmo_id(self):
        wrong = deepcopy(self.results["Hard"])
        wrong["MAP_ROUTE104_MR_BRINEYS_HOUSE"]["id"] = "76.30"
        with self.assertRaises(AssertionError):
            render(self.results["Normal"], wrong)

    def test_rejeita_porta_ou_retorno_incorreto(self):
        with ZipFile(HERE / "Normal.zip") as z:
            rows = json.loads(z.read("portas.json"))["resultados"]
        (room,) = [r for r in rows if r["indices"] == [98, 31]]
        validate_fixed(self.maps, self.cart.ids, room)
        for field in ("porta_externa", "porta_interna", "arrival", "return"):
            with self.subTest(field=field), self.assertRaises(AssertionError):
                validate_fixed(self.maps, self.cart.ids, dict(room, **{field: [99, 99]}))

    def test_casas_com_mesma_planta_e_portos_distintos(self):
        for ed, result in self.results.items():
            a, b = [result[self.cart.ids[k]] for k in [(17, 0), (76, 30)]]
            self.assertEqual(a["layout"], b["layout"])
            self.assertIn("76.49", a["acesso"])
            self.assertIn("76.57", b["acesso"])
            with ZipFile(HERE / f"{ed}.zip") as z:
                cases = json.loads(z.read("legado/resultado.json"))["casos"]
                bad = dict(cases["17.0"], porto=cases["76.30"]["porto"])
                with self.assertRaises(AssertionError):
                    check_old(z, ed, (17, 0), bad, self.incoming, self.outgoing)
                with self.assertRaises(AssertionError):
                    check_old(z, ed, (17, 0), cases["17.0"], {(17, 0): {(0, 19)}}, self.outgoing)

    def test_rejeita_fachada_redirecionada_para_a_casa_antiga(self):
        changed = dict(self.maps)
        changed[0, 19] = deepcopy(self.maps[0, 19])
        for w in changed[0, 19]["warp_events"]:
            if (w["x"], w["y"]) == (16, 50):
                w["dest_map"] = self.cart.ids[17, 0]
        with self.assertRaises(AssertionError):
            check_route104(self.cart, changed)

    def test_camaras_e_captura_sao_distintas(self):
        for result in self.results.values():
            chambers = [r for r in result.values() if r["lote"] == 5]
            self.assertEqual(sum(r["prova"] == "porta" for r in chambers), 104)
            self.assertEqual(sum(r["grupo"] == "espécie fora de Gen 1–4" for r in chambers), 70)
            self.assertEqual(result[self.cart.ids[98, 32]]["grupo"], "legado")
            self.assertIn("ovo", result[self.cart.ids[97, 25]]["registro"])


if __name__ == "__main__":
    main()
