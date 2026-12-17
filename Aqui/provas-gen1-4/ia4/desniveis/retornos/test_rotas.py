"""Controles em memória com os dois pares de provas. Nenhuma visita no emulador."""

import unittest

import rotas as r


class Retornos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = []
        for ed in ("Normal", "Hard"):
            data = (r.ROOT / f"roms/Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes()
            floors = {room: r.load_floor(data, room) for room in r.FLOORS}
            seed = (r.IA2 / f"24-insignias/{ed.lower()}-24-insignias.sav").read_bytes()
            flags = r.slots(seed)[1][1][r.PAYLOAD :][r.FLAGS]
            cls.cases.append((floors, r.links(floors, ed), r.occupied(floors, flags)))

    def test_tabela_nas_duas_edicoes(self):
        expected = r.table(r.HERE / "rotas.tsv")
        self.assertEqual(
            [i["ponto"] for i in expected if i["origem"] != i["fim"]],
            ["4-1_12-13", "4-1_5-15"],
        )
        for edition in ("Normal", "Hard"):
            self.assertEqual(r.audit(edition), expected)

    def test_maxie_nao_e_chao_livre(self):
        for floors, gates, blocked in self.cases:
            self.assertIn(r.MAXIE, blocked)
            self.assertNotIn((16, 22), floors[24, 91][0])
            self.assertIsNone(r.step(floors, gates, blocked, (r.TALK, 0), "L"))
            self.assertEqual(
                r.step(floors, gates, blocked - {r.MAXIE}, (r.TALK, 0), "L")[0][0],
                r.MAXIE,
            )
            start, end = ((24, 86), 20, 25), ((24, 86), 20, 23)
            with self.assertRaises(AssertionError):
                r.route(floors, gates, blocked - {r.MAXIE}, start, end)
            self.assertIsNone(
                r.search(floors, gates, blocked | {r.TALK}, start, r.TALK)
            )

    def test_script_sem_retirar_maxie(self):
        for ed in ("Normal", "Hard"):
            data = (r.ROOT / f"roms/Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes()
            header = r.pointer(data, r.pointer(data, r.TABLE + 24 * 4) + 91 * 4)
            objects = r.pointer(data, r.pointer(data, header + 4) + 4)
            script = r.pointer(data, objects + 5 * 24 + 16)
            sample = bytearray(data[script : script + 0x12D])
            r.check_maxie(sample, 0)
            sample[0x11C] = 1
            with self.assertRaises(AssertionError):
                r.check_maxie(sample, 0)

    def test_desembarque_de_lavaridge_incorreto(self):
        for ed, (floors, gates, blocked) in zip(
            ("Normal", "Hard"), self.cases, strict=True
        ):
            wells = r.wells_for(ed)
            wells[-1]["landing"] = [12, 12]
            with self.assertRaises(AssertionError):
                r.well_path(floors, gates, blocked, wells)

    def test_observacao_com_salto_invertido(self):
        for floors, _, _ in self.cases:
            with self.assertRaises(AssertionError):
                r.verify_jump("35-115_11-5", [10, 5, 12, 5], "oeste", floors, {})

    def test_escada_ausente_ou_desembarque_ocupado(self):
        for floors, gates, blocked in self.cases:
            start, goal = ((35, 115), 10, 5), ((35, 115), 12, 5)
            missing = gates.copy()
            del missing[(35, 120), 11, 7]
            self.assertIsNone(r.search(floors, missing, blocked, start, goal))
            self.assertIsNone(
                r.search(floors, gates, blocked | {((35, 120), 5, 9)}, start, goal)
            )

    def test_gelo_depende_da_segunda_passagem(self):
        for floors, gates, blocked in self.cases:
            state = ((r.ICE, 9, 11), 0)
            for direction in "NN":
                state, _ = r.step(floors, gates, blocked, state, direction)
                self.assertEqual(state[0][0], r.ICE)
            state, _ = r.step(floors, gates, blocked, state, "S")
            self.assertEqual(state[0], ((35, 112), 9, 10))

    def test_pocos_nao_desembarcam_na_boca(self):
        for _, gates, _ in self.cases:
            self.assertEqual(gates[(4, 2), 12, 12], ((4, 1), 13, 12))
            self.assertEqual(gates[(4, 2), 5, 14], ((4, 1), 6, 14))

    def test_sem_saidas_para_outros_locais(self):
        for _, gates, _ in self.cases:
            self.assertNotIn(((24, 86), 10, 34), gates)
            self.assertNotIn(((35, 115), 6, 9), gates)
            self.assertTrue(all(dest[0] in r.FLOORS for dest in gates.values()))


if __name__ == "__main__":
    unittest.main()
