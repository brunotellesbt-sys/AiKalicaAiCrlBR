"""Reproduzir o conflito #357 / #404 e falhas isoladas sem editar os downloads."""

from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from hashlib import sha256
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decisoes as d

sys.path.insert(0, str(d.ROOT / "tools/hoenn"))
from gen1_4_downloads import rom_at_layer


class Registro(unittest.TestCase):
    def setUp(self):
        self.base = json.loads(d.REGISTRO.read_text())
        self.primeiro = self.base[0]

    def test_historico(self):
        for modificado in (
            [],
            self.base[1:],
            self.base[::-1],
            [dict(self.primeiro, pedido="outro"), *self.base[1:]],
        ):
            with self.subTest(registro=modificado), self.assertRaises(ValueError):
                d.vigentes(modificado, self.base)

    def test_fontes_e_conflitos(self):
        for alteracao in (
            dict(revisao=1),
            dict(revisao=3),
            dict(revisao=2, fonte="aviso geral"),
            dict(revisao=2, fonte=self.primeiro["fonte"]),
            dict(revisao=2, teste="porto_vermilion"),
            dict(revisao=2, teste="nao_existe"),
            dict(revisao=2, pedido=""),
        ):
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

    def test_baterias_e_bps_do_canal(self):
        mod = d.ROOT / "mods/hoenn/gen1-4-canal-unico"
        from runpy import run_path

        montar = run_path(str(mod / "montar.py"))
        for ed in ("Normal", "Hard"):
            with self.subTest(ed=ed), ZipFile(mod / f"{ed}.zip") as z:
                data = rom_at_layer(d.ROOT, ed, mod.name)
                anterior = montar["parent"](data, ed)
                self.assertEqual(montar["install"](anterior, ed), data)
                self.assertIsNone(z.testzip())
                for tag, rom in [("antes", anterior), ("depois", data)]:
                    campo = json.loads(z.read(f"{tag}/campo.json"))
                    self.assertEqual(campo["rom"], sha256(rom).hexdigest())
                for escala in ("atlas-1x", "atlas-2x"):
                    self.assertEqual(campo["gps"][escala], [128, 96])
                for trecho, passos in [("canal", 135), ("cais", 82), ("rota6", 1)]:
                    rota = campo["steps"][trecho]
                    self.assertEqual(len(rota), 2 * passos + 1)
                    self.assertEqual(rota, rota[::-1])
                casos = json.loads(z.read("depois/baterias.json"))
                self.assertEqual(len(casos), 9)
                for nome, caso in casos.items():
                    self.assertEqual(caso["camera"], 210)
                    for tag in ("antes", "depois"):
                        bateria = z.read(f"{tag}/{nome}.sav")
                        self.assertEqual(len(bateria), 131072)
                        self.assertEqual(sha256(bateria).hexdigest(), caso[tag])

    def test_mata_fallarbor(self):
        from runpy import run_path
        camada = "gen1-4-mata-fallarbor"
        mod = run_path(str(d.ROOT / "mods/hoenn" / camada / "montar.py"))
        for ed in ("Normal", "Hard"):
            with self.subTest(ed=ed):
                atual = rom_at_layer(d.ROOT, ed, camada)
                base = mod["parent"](atual, ed)
                self.assertEqual(atual, mod["install"](base, ed))
                d.mata_fallarbor(d.Jogo(atual))
                with self.assertRaisesRegex(ValueError, "museu"):
                    d.mata_fallarbor(d.Jogo(base))
                for inicio, tamanho, erro in [
                    (0x12E9D04 + 2 * (15 * 100 + 2), 2, "árvores"),
                    (0x11467E8 + 0x19C * 16, 16, "telhado"),
                    (0x46EB20, 4, "fundo"),
                    (0x479300, 6, "fundo"),
                ]:
                    copia = bytearray(atual)
                    copia[inicio:inicio+tamanho] = base[inicio:inicio+tamanho]
                    with self.assertRaisesRegex(ValueError, erro):
                        d.mata_fallarbor(d.Jogo(bytes(copia)))

    def test_mar_85_94(self):
        from runpy import run_path

        camada = "gen1-4-mar-85-94"
        mod = run_path(str(d.ROOT / "mods/hoenn" / camada / "montar.py"))
        for ed in ("Normal", "Hard"):
            with self.subTest(ed=ed):
                atual = rom_at_layer(d.ROOT, ed, camada)
                base = mod["parent"](atual, ed)
                self.assertEqual(mod["install"](base, ed), atual)
                with self.assertRaisesRegex(ValueError, "conexão"):
                    d.mar_85_94(d.Jogo(base))
                d.mar_85_94(d.Jogo(atual))
                for p, erro in [
                    (mod["GRID"] + 2 * (28 * 31 + 14), "canal de Surf"),
                    (0x14CE9CC + 8, "canal de Surf"),
                    (0x4DF478 + 8 * 369 + 7, "Atlas físico"),
                ]:
                    copia = bytearray(atual)
                    if erro == "Atlas físico":
                        copia[p] = base[p]
                    else:
                        copia[p:p+2] = bytes.fromhex("f915")
                    with self.assertRaisesRegex(ValueError, erro):
                        d.mar_85_94(d.Jogo(bytes(copia)))
                for z in (1, 2):
                    copia = bytearray(atual)
                    pixels = d.atlas_journey.read(copia, z)
                    pixels[(224 * 92 * z + 141) * z] = 1
                    d.atlas_journey.encode(copia, pixels, z)
                    with self.assertRaisesRegex(ValueError, "Big Map"):
                        d.mar_85_94(d.Jogo(bytes(copia)))

    def test_fuchsia_seafoam(self):
        from runpy import run_path

        camada = "gen1-4-fuchsia-seafoam"
        mod = run_path(str(d.ROOT / "mods/hoenn" / camada / "montar.py"))
        for ed in ("Normal", "Hard"):
            with self.subTest(ed=ed):
                atual = rom_at_layer(d.ROOT, ed, camada)
                base = mod["parent"](atual, ed)
                self.assertEqual(mod["install"](base, ed), atual)
                with self.assertRaisesRegex(ValueError, "conexão"):
                    d.fuchsia_seafoam(d.Jogo(base))
                jogo = d.Jogo(atual)
                d.fuchsia_seafoam(jogo)
                for key, x in (((91, 12), 3), ((91, 53), 19)):
                    off = jogo.game.layouts[jogo.game.lids[key]] + 12
                    tile = d.unpack_from("<I", atual, off)[0] - 0x08000000 + x * 2
                    bloqueio = atual[:tile] + bytes.fromhex("4316") + atual[tile + 2:]
                    with self.assertRaisesRegex(ValueError, "passagem de Surf"):
                        d.fuchsia_seafoam(d.Jogo(bloqueio))
                gps = atual[:0x4EBD68] + base[0x4EBD68:0x4EBD6C] + atual[0x4EBD6C:]
                with self.assertRaisesRegex(ValueError, "GPS"):
                    d.fuchsia_seafoam(d.Jogo(gps))

    def test_ponte_vermilion(self):
        from runpy import run_path

        camada = "gen1-4-ponte-vermilion"
        pack = run_path(str(d.ROOT / "mods/hoenn" / camada / "montar.py"))
        for ed in ("Normal", "Hard"):
            with self.subTest(ed=ed):
                nova = rom_at_layer(d.ROOT, ed, camada)
                anterior = pack["parent"](nova, ed)
                self.assertEqual(pack["install"](anterior, ed), nova)
                with self.assertRaisesRegex(ValueError, "linha dos faróis"):
                    d.ponte_vermilion(d.Jogo(anterior))
                d.ponte_vermilion(d.Jogo(nova))
                jogo = d.Jogo(nova)
                grade = jogo.grade
                def truncada(k):
                    rows = grade(k)
                    if k == (37, 5):
                        rows[39] = rows[39][:21] + (0x152B,) * 5 + rows[39][26:]
                    return rows
                jogo.grade = truncada
                with self.assertRaisesRegex(ValueError, "ponte de Vermilion"):
                    d.ponte_vermilion(jogo)

    def test_costa_36(self):
        from runpy import run_path

        camada = "gen1-4-costa-36"
        mod = run_path(str(d.ROOT / "mods/hoenn" / camada / "montar.py"))
        for ed in ("Normal", "Hard"):
            atual = rom_at_layer(d.ROOT, ed, camada)
            base = mod["parent"](atual, ed)
            self.assertEqual(mod["install"](base, ed), atual)
            antes, depois = d.Jogo(base), d.Jogo(atual)
            for teste in (d.foz_norte, d.cais_cinnabar, d.tapetes_blaine):
                with self.subTest(ed=ed, teste=teste.__name__):
                    with self.assertRaises(ValueError):
                        teste(antes)
                    teste(depois)

    def test_marcador_114(self):
        from runpy import run_path

        camada = "gen1-4-big-map-114"
        mod = run_path(str(d.ROOT / "mods/hoenn" / camada / "montar.py"))
        for ed in ("Normal", "Hard"):
            with self.subTest(ed=ed):
                atual = rom_at_layer(d.ROOT, ed, camada)
                base = mod["parent"](atual, ed)
                with self.assertRaisesRegex(ValueError, "sem projeção da 114"):
                    d.marcador_114(d.Jogo(base))
                self.assertEqual(mod["install"](base, ed), atual)
                d.marcador_114(d.Jogo(atual))
                # Não alterar mapas, colisões, outras rotinas ou gráficos.
                for a, b in [(0, 0x46E010), (0x46E014, 0x4F1FC0), (0x4F1FF4, len(base))]:
                    self.assertTrue(base[a:b] == atual[a:b])

    def test_uma_escala_errada(self):
        for z in (1, 2):
            rom = bytearray(self.antes)
            a = d.atlas_journey.read(rom, z)
            for y in range(96 * z, 97 * z):
                start = (y * 224 + 119) * z
                a[start : start + 9 * z] = bytes([2]) * 9 * z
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
                camada = "gen1-4-canal-unico" if ed == "Normal" else "gen1-4-surf-403"
                (pasta / nome).write_bytes(rom_at_layer(d.ROOT, ed, camada))
            pedidos = d.vigentes(json.loads(d.REGISTRO.read_text())[:3], [])
            with redirect_stdout(StringIO()), self.assertRaises(ValueError) as erro:
                d.validar(pasta, pedidos)
            self.assertIn("Hard diverge de SHA256SUMS", str(erro.exception))
            self.assertIn("Hard · atalho-129", str(erro.exception))
            self.assertNotIn("Normal · atalho-129", str(erro.exception))
