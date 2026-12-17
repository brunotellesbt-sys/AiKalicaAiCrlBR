"""Verificações locais independentes das ROMs para o comparador da IA 2."""

import unittest
from conferir import compare, profile, reach


class Guardas(unittest.TestCase):
    def test_salto_so_no_sentido_permitido(self):
        # Piso em 0 e 2, salto leste no meio. A fileira inferior cria a volta.
        terrain = (3, 56, 3)
        self.assertEqual(reach(3, 1, terrain, 0), {0, 2})
        self.assertEqual(reach(3, 1, terrain, 2), {2})
        self.assertIn(0, reach(3, 2, terrain + (3, 3, 3), 2))
        self.assertNotIn(0, reach(3, 2, terrain + (3, -1, 3), 2))
        self.assertNotIn(0, reach(3, 2, terrain + (3, 4, 3), 2))

    def test_troca_de_direcao_mesmo_com_contagem_igual(self):
        with self.assertRaises(AssertionError):
            compare(((0, 0, 0), (0, 56, 0)), ((0, 0, 0), (0, 57, 0)), 3)

    def test_canto_sem_teleporte_de_linha(self):
        self.assertEqual(reach(2, 2, (3, 56, 3, -1), 0), {0, 2})
        self.assertEqual(reach(2, 2, (3, 56, -1, 3), 0), {0})

    def test_vizinho_de_salto_nao_e_salto_novo(self):
        old = ((0x3646, 0x3201), (56, 8))
        new = ((0x3646, 0x323F), (56, 97))
        result = compare(old, new, 2)
        self.assertEqual(result["salto_e_vizinhos"], [[1, 0, 8, 97]])
        self.assertEqual(result["perfil"], [])
        self.assertEqual(profile(*new), (56, 3))
