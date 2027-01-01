"""Reproduzir o conflito #357 / #404 e falhas isoladas sem editar os downloads."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decisoes as d
sys.path.insert(0, str(d.ROOT / "tools/hoenn"))
from gen1_4_downloads import rom_at_layer


class Registro(unittest.TestCase):
    def setUp(self):
        self.base = json.loads(d.REGISTRO.read_text())
        self.primeiro = self.base[0]

    def test_historico(self):
        for modificado in ([], self.base[1:], self.base[::-1],
                           [dict(self.primeiro, pedido="outro"), *self.base[1:]]):
            with self.subTest(registro=modificado), self.assertRaises(ValueError):
                d.vigentes(modificado, self.base)

    def test_fontes_e_conflitos(self):
        for alteracao in (dict(revisao=1), dict(revisao=3), dict(revisao=2, fonte="aviso geral"),
                          dict(revisao=2, fonte=self.primeiro["fonte"]),
                          dict(revisao=2, teste="porto_vermilion"),
                          dict(revisao=2, teste="nao_existe"), dict(revisao=2, pedido="")):
            novo = dict(self.primeiro, fonte=self.primeiro["fonte"] + "0")
            novo.update(alteracao)
            with self.subTest(alteracao=alteracao), self.assertRaises(ValueError):
                d.vigentes([self.primeiro, novo], [self.primeiro])

    def test_ultimo_pedido_por_assunto(self):
        antigo = dict(self.primeiro, fonte=self.primeiro["fonte"] + "1", teste="superado")
        novo = dict(self.primeiro, revisao=2)
        ativos = d.vigentes([antigo, self.base[1], novo], [antigo])
        self.assertEqual(ativos, {novo["assunto"]: novo, self.base[1]["assunto"]: self.base[1]})


class Regressao(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Versões históricas usadas apenas como controles negativos.
        cls.antes = rom_at_layer(d.ROOT, "Normal", "gen1-4-mansao")
        cls.depois = rom_at_layer(d.ROOT, "Normal", "gen1-4-surf-403")

    def test_rollback_integral_tambem_falha(self):
        antes, depois = d.Jogo(self.antes), d.Jogo(self.depois)
        d.sem_atalho_129(antes)
        d.canal_inferior(antes)
        with self.assertRaisesRegex(ValueError, "Rota 6"):
            d.porto_vermilion(antes)
        d.porto_vermilion(depois)
        with self.assertRaisesRegex(ValueError, "atalho superior"):
            d.sem_atalho_129(depois)
        with self.assertRaisesRegex(ValueError, "conexão"):
            d.canal_inferior(depois)

    def test_uma_escala_errada(self):
        for z in (1, 2):
            rom = bytearray(self.antes)
            a = d.atlas_journey.read(rom, z)
            for y in range(96*z, 97*z):
                start = (y*224 + 119)*z
                a[start:start+9*z] = bytes([2])*9*z
            d.atlas_journey.encode(rom, a, z)
            with self.subTest(zoom=z), self.assertRaisesRegex(ValueError, f"Big Map {z}×"):
                d.sem_atalho_129(d.Jogo(rom))

    def test_uma_volta_errada(self):
        jogo = d.Jogo(self.antes)
        saidas = jogo.saidas
        jogo.saidas = lambda k: [] if k == (94, 74) else saidas(k)
        with self.assertRaisesRegex(ValueError, r"\(94, 74\) up"):
            d.canal_inferior(jogo)

    def test_uma_edicao_errada(self):
        with TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            for ed in ("Normal", "Hard"):
                nome = f"Pokemon-Journey-Gen1-4-{ed}.gba"
                (pasta / nome).write_bytes(self.antes if ed == "Normal" else self.depois)
            pedidos = d.vigentes(json.loads(d.REGISTRO.read_text()), [])
            with self.assertRaises(ValueError) as erro:
                d.validar(pasta, pedidos)
            self.assertIn("Hard diverge de SHA256SUMS", str(erro.exception))
            self.assertIn("Hard · atalho-129", str(erro.exception))
            self.assertNotIn("Normal · atalho-129", str(erro.exception))
