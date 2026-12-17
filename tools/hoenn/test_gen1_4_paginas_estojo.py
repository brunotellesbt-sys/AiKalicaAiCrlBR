"""Páginas do cartão local nas edições Gen 1–4 Normal e Hard."""

import json
import struct
import unittest
from pathlib import Path
from runpy import run_path
from unittest.mock import patch
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer
from PIL import Image
from test_gen1_4_estojo import PAGES, STRIP, capture, digest, occupancy
from test_lavender_save_migration import latest_save_block

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-paginas-estojo"
PROOF = ROOT / "Aqui/provas-gen1-4/ia4/paginas-estojo"
M = run_path(str(PACK / "montar.py"))
BAND = (70, 111, 220, 120)
# Recortes conferidos no mGBA, na ordem Hoenn, Kanto e Extras.
REFERENCES = {
    "completo": ("c36f098df77c8ce5", "9cd65a9a6ac87c60", "c392ddc2ca3c3864"),
    "parcial": ("114a3e312d9bce15", "802c68b5111fead8", "eaa6cc7ea3de5402"),
    "vazio": ("e691f1730584a310", "0db1c282d85f9670", "20c03bf5deec6514"),
    "nove": ("38ee1a1b807ab3e7", "fcba588e2fd7b076", "79a0a9923408681c"),
    "dez": ("958cda55b869b7f2", "4768efeeff79ddbb", "0b9b2769bff74c32"),
}


def channel_view(path):
    # A animação da água pode estar em outra fase em cada abertura.
    # A coluna de água e o recife de referência são do mesmo quadro.
    with Image.open(path) as frame:
        if frame.size != (240, 160):
            raise ValueError(path)
        screen = frame.convert("RGB")
    reef = screen.crop((160, 88, 176, 104))
    water = screen.crop((144, 104, 224, 160))
    border = all(screen.crop((x, 88, x + 16, 104)) == reef for x in range(0, 80, 16))
    distinct = reef != water.crop((0, 0, 16, 16))
    return border and distinct, screen.crop((0, 104, 80, 160)) == water


class BadgePages(unittest.TestCase):
    def test_card_only_and_exact_reversal(self):
        prior = json.loads(
            (PACK.parent / "gen1-4-camera-114/manifest.json").read_bytes()
        )
        for ed in ("Normal", "Hard"):
            rom = rom_at_layer(ROOT, ed, PACK.name)
            base = M["parent"](rom, ed)
            self.assertEqual(digest(base), prior[ed]["rom_sha256"])
            self.assertEqual(M["install"](base, ed), rom)
            with self.assertRaises(ValueError):
                M["install"](rom, ed)
            # Todo o restante, inclusive as rotinas de Continue, permanece igual.
            cursor = 0
            for a, b in [
                (0x22E938, 0x22E939),
                (0x22E93A, 0x22E93B),
                (0x22E942, 0x22E943),
                (0x22E94E, 0x22E94F),
                (0x22EA3A, 0x22EA5C),
                (0x22EAC0, 0x22EAC4),
                (0x22EAC8, 0x22EACC),
                (0x452352, 0x452392),
            ]:
                self.assertEqual(rom[cursor:a], base[cursor:a])
                cursor = b
            self.assertEqual(rom[cursor:], base[cursor:])
            # B Thumb com deslocamento negativo para o desenho compartilhado.
            branch = struct.unpack_from("<H", rom, 0x22EA3A)[0]
            self.assertEqual(branch >> 10, 0b111001)
            self.assertEqual(0x22EA3E + 2 * ((branch & 0x7FF) - 2048), 0x22E934)
            for i, slot in enumerate((0x22EAC0, 0x22EAC8, 0x22EACC)):
                self.assertEqual(base.count(base[slot : slot + 4]), 1)
                text = struct.unpack_from("<I", rom, slot)[0] - 0x08000000
                self.assertEqual(text, (0x22EA3C, 0x452372, 0x452352)[i])
                self.assertEqual(
                    rom[text : text + 6],
                    bytes([0xC6, 0x7B, 0xA2 + i, 0xBA, 0xA4, 0x7C]),
                )
                self.assertEqual(rom[text + 6], 0xCC)
                self.assertEqual(rom[text + 31], 0xFF)

    def test_card_and_camera_do_not_overlap(self):
        for ed in ("Normal", "Hard"):
            current = rom_at_layer(ROOT, ed, PACK.name)
            before = rom_at_layer(ROOT, ed, "gen1-4-foz")
            recorded = M["transform"](before)
            # As duas regiões da câmera precisam ser a única diferença em relação
            # ao par das capturas do cartão. Não instalar um BPS na base incorreta.
            camera = rom_at_layer(ROOT, ed, "gen1-4-camera-114")
            expected = bytearray(recorded)
            for first, last in ((0x151786, 0x15178A), (0x4F3B50, 0x4F3B90)):
                self.assertEqual(before[first:last], recorded[first:last])
                expected[first:last] = camera[first:last]
            self.assertEqual(digest(expected), digest(current))
            with self.assertRaises(ValueError):
                M["install"](before, ed)
            with self.assertRaises(ValueError):
                M["parent"](recorded, ed)

    def test_all_nine_transitions_and_captions(self):
        for ed in ("Normal", "Hard"):
            folder = PROOF / ed
            info = json.loads((folder / "resultado.json").read_bytes())
            # As telas arquivadas foram gravadas sobre a foz, antes da câmera.
            estuary = rom_at_layer(ROOT, ed, "gen1-4-foz")
            self.assertEqual(info["antes"], digest(estuary))
            self.assertEqual(info["rom"], digest(M["transform"](estuary)))
            self.assertEqual(
                set(info["entradas"]), set(REFERENCES) | {"antes", "continue"}
            )
            for i, page in enumerate(PAGES):
                before = capture(folder, "antes", page)
                full = capture(folder, "completo", page)
                empty = capture(folder, "vazio", page)
                self.assertNotEqual(
                    before.crop(BAND).tobytes(), full.crop(BAND).tobytes()
                )
                for rect in [
                    (0, 111, 70, 120),
                    (220, 111, 240, 120),
                    (0, 120, 240, 160),
                ]:
                    self.assertEqual(
                        before.crop(rect).tobytes(), full.crop(rect).tobytes()
                    )
                for state, refs in REFERENCES.items():
                    img = capture(folder, state, page)
                    self.assertEqual(digest(img.crop(BAND).tobytes())[:16], refs[i])
                    self.assertEqual(occupancy(img, empty), info["mascaras"][state][i])
                again = capture(folder, "continue", page)
                self.assertEqual(
                    full.crop(STRIP).tobytes(), again.crop(STRIP).tobytes()
                )
            for case, events in info["entradas"].items():
                self.assertEqual(
                    [(k, p) for k, p, _ in events],
                    [
                        (0, 0),
                        (256, 1),
                        (256, 2),
                        (256, 0),
                        (512, 2),
                        (512, 1),
                        (512, 0),
                        (4, 1),
                        (4, 2),
                        (4, 0),
                    ],
                )
                for _, page, expected in events:
                    image = capture(folder, case, PAGES[page])
                    self.assertEqual(digest(image.crop(STRIP).tobytes()), expected)

    def test_save_without_movement_or_flag_changes(self):
        for ed in ("Normal", "Hard"):
            folder = PROOF / ed
            info = json.loads((folder / "resultado.json").read_bytes())
            with ZipFile(PROOF.parent / "plantas-235/provas.zip") as archive:
                seed = archive.read(f"{ed}/lados/foto11.sav")
            saved = (folder / "cartao.sav").read_bytes()
            self.assertEqual(digest(seed), info["foto11"])
            self.assertEqual(digest(saved), info["save"])
            self.assertNotEqual(seed, saved)
            a, b = map(latest_save_block, (seed, saved))
            for data in (a, b):
                self.assertEqual(struct.unpack_from("<hhBB", data), (22, 52, 87, 3))
            self.assertEqual(a[0x1E30:0x2198], b[0x1E30:0x2198])

    def test_published_pair_matches_card_release(self):
        report = json.loads((PROOF / "pages-266.json").read_bytes())
        self.assertTrue(report["passed"] and report["bundled_mgba"])
        self.assertEqual(len(report["checks"]), 2)
        for edition, row in zip(("Normal", "Hard"), report["checks"]):
            name = f"Pokemon-Journey-Gen1-4-{edition}.gba"
            self.assertEqual(row["file"], name)
            self.assertEqual(row["actual_game_name"], name)
            self.assertEqual(row["downloaded_bytes"], 32 * 1024 * 1024)
            self.assertEqual(row["rom_sha256"], M["metadata"](edition)["rom_sha256"])
            self.assertEqual(row["download_sha256"], row["rom_sha256"])
            self.assertGreater(row["native_frames"], 360)

    def test_extra_badges_across_both_save_slots(self):
        audit = run_path(str(PROOF / "recompensas.py"))
        expected = [
            "MORTY",
            "WHITNEY",
            "STEVEN",
            "BUGSY",
            "CANDICE",
            "CLAIR",
            "KAREN",
            "OAK",
        ]
        with ZipFile(audit["ARCHIVE"]) as archive:
            for ed in ("Normal", "Hard"):
                rows = list(audit["recorded"](archive, ed))
                self.assertEqual([key for key, _, _ in rows], expected)

    def test_reject_another_gyms_save_with_the_same_total(self):
        audit = run_path(str(PROOF / "recompensas.py"))
        with ZipFile(audit["ARCHIVE"]) as archive:
            read = archive.read

            def swapped(name):
                # Ambas as baterias finais têm 24/24 e checksums válidos.
                return read(name.replace("/0-volta.sav", "/1-volta.sav"))

            with patch.object(archive, "read", swapped):
                for ed in ("Normal", "Hard"):
                    with self.assertRaisesRegex(ValueError, "sequência dos saves"):
                        list(audit["recorded"](archive, ed))

    def test_channel_reef_and_water_before_and_after_continue(self):
        camera = PROOF.parents[1] / "ia3/rota114/divisas"
        for ed in ("Normal", "Hard"):
            # O #264 conservava a fileira superior, mas repetia recifes abaixo.
            self.assertEqual(channel_view(camera / f"{ed}-antes.png"), (True, False))
            self.assertEqual(channel_view(camera / f"{ed}-canal.png"), (True, True))
            for phase in ("entrada", "continue"):
                with self.subTest(edition=ed, phase=phase):
                    path = PROOF / "canal" / ed / f"{phase}.png"
                    self.assertEqual(channel_view(path), (True, True))

    def test_integrated_card_on_edited_channel(self):
        evidence = PROOF.parents[1] / "ia3/rota114/divisas/antes.zip"
        for ed in ("Normal", "Hard"):
            folder = PROOF / "canal" / ed
            info = json.loads((folder / "registro.json").read_bytes())
            self.assertEqual(info["rom"], M["metadata"](ed)["rom_sha256"])
            with ZipFile(evidence) as z:
                src = json.loads(z.read(f"{ed}/oeste/107-00/registro.json"))
                self.assertEqual(src["files"]["local.sav"], info["origem"])
                seed = z.read("blobs/" + info["origem"])
            saved = (folder / "canal.sav").read_bytes()
            self.assertEqual(digest(seed), info["origem"])
            self.assertEqual(digest(saved), info["save"])
            self.assertNotEqual(seed, saved)
            a, b = map(latest_save_block, (seed, saved))
            for data in (a, b):
                self.assertEqual(struct.unpack_from("<hhBB", data), (2, 30, 96, 8))
            self.assertEqual(a[0x1E30:0x2198], b[0x1E30:0x2198])
            old = json.loads((PROOF / ed / "resultado.json").read_bytes())
            for phase in ("entrada", "continue"):
                self.assertEqual(info[phase], old["entradas"]["completo"])
                for _, page, expected in info[phase]:
                    image = capture(folder, phase, PAGES[page])
                    self.assertEqual(digest(image.crop(STRIP).tobytes()), expected)
