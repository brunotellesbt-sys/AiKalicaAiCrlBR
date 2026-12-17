"""Verificações locais independentes das ROMs para o comparador da IA 2."""

from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from conferir import ROOT, compare, load_reference, profile, reach


class Guardas(unittest.TestCase):
    def test_leitor_de_etapas_exige_referencia_exata(self):
        expected = sha256(b"foz").hexdigest()
        reader = Mock(return_value=b"foz")
        with patch("conferir.run_path", return_value={"rom_at_layer": reader}):
            self.assertEqual(load_reference(None, "Normal", expected), b"foz")
            reader.assert_called_once_with(ROOT, "Normal", "gen1-4-foz")
            reader.return_value = b"outra etapa"
            with self.assertRaises(ValueError):
                load_reference(None, "Normal", expected)

    def test_camera_sem_leitor_de_etapas(self):
        reader = Mock(return_value=b"foz")
        with patch("conferir.run_path", return_value={"before_camera": reader}):
            data = load_reference(None, "Hard", sha256(b"foz").hexdigest())
            reader.assert_called_once_with(ROOT, "Hard")
            self.assertEqual(data, b"foz")

    def test_arquivo_explicito_incorreto_nao_recua_para_rom_local(self):
        with TemporaryDirectory() as tmp, patch("conferir.run_path") as pack:
            folder = Path(tmp)
            (folder / "Pokemon-Journey-Gen1-4-Hard.gba").write_bytes(b"invalida")
            with self.assertRaises(ValueError):
                load_reference(folder, "Hard", sha256(b"foz").hexdigest())
            pack.assert_not_called()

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
