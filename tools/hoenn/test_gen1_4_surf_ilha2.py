"""Two Island, a curva da Rota 97 e o mar entre as praias de Kindle Road."""

import json
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from runpy import run_path
from struct import pack_into, unpack_from
from unittest import TestCase
from zipfile import Path as ZipPath, ZipFile

from gen1_4_downloads import rom_at_layer
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-surf-ilha2"
build = run_path(str(MOD / "montar.py"))
from atlas_journey import chart, read
from campanha import Campaign, pointer

SHORE = {
    (12, 7): 0x1123,
    (13, 7): 0x1123,
    (14, 7): 0x1121,
    **{(14, i): 0x1128 for i in range(8, 14)},
    (14, 14): 0x1130,
    (15, 14): 0x1124,
}
WATER = [0x250D, 14, 15, 8]
LAND = [0x250D, 15, 13, 1]
CHART = {
    1: {(64, 47), (138, 27), (138, 28), (138, 29)},
    2: {(x, y) for x in (128, 129) for y in (94, 95)}
    | {(x, y) for x in (276, 277) for y in range(55, 60)},
}


class SurfIlha2(TestCase):
    def test_montagem_grade_e_percurso(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(ed=ed):
                rom = rom_at_layer(ROOT, ed, MOD.name)
                base = build["parent"](rom, ed)
                self.assertEqual(build["install"](base, ed), rom)
                game = Campaign(base)
                self.assertEqual(game.lids[37, 13], 633)
                expected = bytearray(base)
                start = pointer(base, game.layouts[633] + 12)
                for (x, y), tile in SHORE.items():
                    pos = start + 2 * (48 * y + x)
                    self.assertEqual(unpack_from("<H", base, pos)[0], tile | 0x400)
                    pack_into("<H", expected, pos, tile)
                out = build["refresh"](build["draw"](expected))
                self.assertEqual(sha256(out).digest(), sha256(rom).digest())

                self.check_channels(game)
                self.check_atlas(base, rom)
                self.check_proof(ed, base, rom)

    def check_channels(self, game):
        # O traço só pode ocupar água. A grade de campo já era navegável.
        def cell(lid, x, y):
            desc, raw, *_ = game.layout(lid)
            return unpack_from("<H", raw, 2 * (y * desc["width"] + x))[0]

        self.assertEqual(
            [cell(639, 8, y) for y in range(19, 60)],
            [0x311D] + [0x112B] * 39 + [0x310C],
        )
        path = (
            [(29, y) for y in range(55, 64)]
            + [(x, 63) for x in range(28, 22, -1)]
            + [(23, y) for y in range(64, 80)]
        )
        self.assertEqual({cell(1837, x, y) for x, y in path}, {0x112B})

    def test_margem_e_tracos_nos_downloads_atuais(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(ed=ed):
                cart = ROOT / "roms" / f"Pokemon-Journey-Gen1-4-{ed}.gba"
                self.check_download(cart.read_bytes())

    def check_download(self, rom):
        # Ler diretamente a última montagem, sem desfazer as camadas mais novas.
        game = Campaign(rom)
        self.check_channels(game)
        self.assertEqual(game.lids[37, 13], 633)
        desc, raw, *_ = game.layout(633)
        for (x, y), word in SHORE.items():
            offset = 2 * (y * desc["width"] + x)
            self.assertEqual(unpack_from("<H", raw, offset)[0], word)
        for scale, points in CHART.items():
            pixels = read(rom, scale)
            for x, y in points:
                self.assertEqual(pixels[y * 224 * scale + x], 2, (scale, x, y))

    def check_atlas(self, base, rom):
        with (
            Image.open(BytesIO(chart(rom))) as img,
            Image.open(MOD / "atlas.png") as export,
        ):
            self.assertEqual(img.size, export.size)
            self.assertEqual(
                img.convert("RGB").tobytes(), export.convert("RGB").tobytes()
            )
        for scale, patch in CHART.items():
            old, new = read(base, scale), read(rom, scale)
            width = 224 * scale
            diff = {
                (i % width, i // width): (a, b)
                for i, (a, b) in enumerate(zip(old, new, strict=True))
                if a != b
            }
            self.assertEqual(diff, dict.fromkeys(patch, (1, 2)))
            for x, y in [(65, y) for y in range(39, 48)] + [
                (64, y) for y in range(47, 50)
            ]:
                self.assertEqual(new[width * y * scale + x * scale], 2)

    def check_proof(self, ed, base, rom):
        root = MOD / "provas" / ed
        doc = json.loads((root / "campo.json").read_bytes())
        self.assertEqual(doc["antes"], sha256(base).hexdigest())
        self.assertEqual(doc["depois"], sha256(rom).hexdigest())
        cases = doc["casos"]
        batteries = {}
        for prefix, case in cases.items():
            for key, (state, digest) in case["telas"].items():
                file = root / f"{prefix}-{key}.png"
                self.assertEqual(sha256(file.read_bytes()).hexdigest(), digest)
                with Image.open(file) as img:
                    self.assertEqual(img.size, (240, 160))
                    img.verify()
                self.assertEqual(state[0], 0x250D)
            for name, (state, digest) in case["baterias"].items():
                raw = (root / name).read_bytes()
                self.assertEqual(sha256(raw).hexdigest(), digest)
                self.assertEqual(len(raw), 131072)
                batteries[name] = state
        self.assertEqual(
            batteries,
            {
                "agua-antigo.sav": WATER,
                "agua-novo.sav": WATER,
                "a-pe.sav": LAND,
                "grama-antigo.sav": LAND,
                "grama-novo.sav": LAND,
            },
        )
        for tag, state in [("agua", WATER), ("grama", LAND)]:
            self.assertEqual(cases[tag + "-antes"]["telas"]["bloqueio"][0], state)
            case = cases[tag + "-depois"]
            self.assertEqual(case["agua"], list(SHORE.values()))
            for key in ["continue", "retorno"]:
                self.assertEqual(case["telas"][key][0], state)
            self.assertEqual(case["telas"]["pergunta-L"][0], LAND)
        sea = cases["agua-depois"]
        self.assertEqual(sea["telas"]["desembarque"][0], LAND)
        self.assertEqual(sea["telas"]["pergunta-D"][0], LAND)
        x, y = WATER[1:3]
        expected = []
        for cmd in [*"UUR", "L+A", *"UUUUUULLRRDDDDDDDRU", "D+A", "L", "D"]:
            x += int(cmd[0] == "R") - int(cmd[0] == "L")
            y += int(cmd[0] == "D") - int(cmd[0] == "U")
            expected.append([cmd, 0x250D, x, y, 1 if (x, y) == (15, 13) else 8])
        self.assertEqual(sea["passos"], expected)
        self.assertEqual(
            cases["grama-depois"]["passos"], [["L+A", 0x250D, 14, 13, 8], ["R", *LAND]]
        )
        for key, points in [
            ("atlas-1x", {(72, 71), (146, 51), (146, 52), (146, 53)}),
            ("curva", {(x, y) for x in [136, 137] for y in [82, 83]}),
            ("kindle", {(x, y) for x in [134, 135] for y in range(79, 84)}),
        ]:

            def pixels(phase, key=key):
                with Image.open(root / f"agua-{phase}-{key}.png") as img:
                    return img.convert("RGB")

            old, new = pixels("antes"), pixels("depois")
            changes = {
                (x, y): (old.getpixel((x, y)), new.getpixel((x, y)))
                for x in range(240)
                for y in range(160)
                if old.getpixel((x, y)) != new.getpixel((x, y))
            }
            self.assertEqual(
                changes, dict.fromkeys(points, ((115, 189, 239), (49, 107, 181)))
            )

    def read_save(self, file):
        """As duas gravações consecutivas do ensaio, sem confiar na posição do JSON."""
        data = file.read_bytes()
        self.assertEqual(len(data), 131072)
        slots = []
        sections_per_slot = 15  # Journey usa os setores 0–14 em cada gravação.
        for start in (0, sections_per_slot * 4096):
            sectors = {}
            counts = set()
            for i in range(sections_per_slot):
                pos = start + i * 4096
                section, checksum, signature, count = unpack_from(
                    "<HHII", data, pos + 0xFF4
                )
                self.assertEqual(signature, 0x08012025)
                sectors[section] = data[pos : pos + 3968]
                counts.add(count)
                if section == 1:
                    total = sum(unpack_from("<992I", data, pos)) & 0xFFFFFFFF
                    self.assertEqual(checksum, (total + (total >> 16)) & 0xFFFF)
            self.assertEqual(set(sectors), set(range(sections_per_slot)))
            self.assertEqual(len(counts), 1)
            slots.append((counts.pop(), sectors[1]))
        previous, current = sorted(slots)
        self.assertEqual(previous[0] + 1, current[0])
        return previous, current

    def test_continue_nao_restaura_colisao_nem_altera_camera_fora_da_margem(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(ed=ed):
                folder = MOD / "provas" / ed
                records = {
                    file.stem: self.read_save(file) for file in folder.glob("*.sav")
                }
                # Cada SAVE deixou o setor de posição anterior no outro slot.
                for source, dest in (
                    ("agua-antigo", "a-pe"),
                    ("a-pe", "agua-novo"),
                    ("grama-antigo", "grama-novo"),
                ):
                    self.assertEqual(records[source][1], records[dest][0])
                for tag, (_, x, y, _) in (("agua", WATER), ("grama", LAND)):
                    old, new = (
                        records[tag + suffix][1][1] for suffix in ("-antigo", "-novo")
                    )
                    for block in (old, new):
                        self.assertEqual(unpack_from("<hhBB", block), (x, y, 37, 13))
                    # A janela persistida tem 15 colunas e 14 linhas. Na água
                    # a primeira linha de costa fica um passo acima da janela.
                    expected = list(unpack_from("<210H", old, 0x34))
                    for (u, v), word in SHORE.items():
                        if x - 7 <= u <= x + 7 and y - 7 <= v <= y + 6:
                            i = (v - y + 7) * 15 + u - x + 7
                            self.assertEqual(expected[i], word | 0x400)
                            expected[i] = word
                    self.assertEqual(unpack_from("<210H", new, 0x34), tuple(expected))
                self.assertEqual(
                    records["a-pe"][1][1][:6], records["grama-novo"][1][1][:6]
                )
                self.assertEqual(
                    records["a-pe"][1][1][0x34 : 0x34 + 420],
                    records["grama-novo"][1][1][0x34 : 0x34 + 420],
                )

    def test_continue_da_ilha_2_apos_cerulean(self):
        """Dois cartuchos por edição, com as mesmas baterias de partida do #323."""
        for ed in ("Normal", "Hard"):
            original = MOD / "provas" / ed
            baseline = json.loads((original / "campo.json").read_bytes())
            sources = {
                name: sha256((original / name).read_bytes()).hexdigest()
                for name in ("agua-antigo.sav", "grama-antigo.sav")
            }
            rom = rom_at_layer(ROOT, ed, "gen1-4-cerulean-cais")
            hashes = {"324": baseline["depois"], "331": sha256(rom).hexdigest()}
            game = Campaign(rom)
            self.assertEqual(game.lids[37, 13], 633)
            desc, raw, *_ = game.layout(633)
            # O #329 liberou a linha sob o telhado. Só duas casas entram na câmera.
            offset = (8 * desc["width"] + 7) * 2
            pier = unpack_from("<2H", raw, offset)
            self.assertEqual(pier, (0x13F1, 0x13F2))
            with ZipFile(MOD / "provas" / f"integracao-{ed}.zip") as archive:
                frames = {}
                for pr, expected in hashes.items():
                    with self.subTest(ed=ed, pr=pr):
                        root = ZipPath(archive, pr + "/")
                        doc = json.loads((root / "campo.json").read_bytes())
                        self.assertEqual(doc["origem"], sources)
                        self.assertEqual(doc["rom"], expected)
                        frames[pr] = self.check_replay(root, doc["casos"], baseline["casos"])
                        self.check_replay_saves(root, original, pier if pr == "331" else ())
                self.assertEqual(set(frames), {"324", "331"})
                self.assertEqual(frames["324"], frames["331"])

    def check_replay(self, root, cases, baseline):
        self.assertEqual(set(cases), {"agua-depois", "grama-depois"})
        frames = {}
        for tag, case in cases.items():
            ref = baseline[tag]
            self.assertEqual(case["passos"], ref["passos"])
            self.assertEqual(case["agua"], ref["agua"])
            for key in ("telas", "baterias"):
                self.assertEqual(case[key].keys(), ref[key].keys())
                for name, (pos, digest) in case[key].items():
                    self.assertEqual(pos, ref[key][name][0])
                    path = name if key == "baterias" else f"{tag}-{name}.png"
                    data = (root / path).read_bytes()
                    self.assertEqual(sha256(data).hexdigest(), digest)
                    if key == "telas":
                        with Image.open(BytesIO(data)) as img:
                            self.assertEqual(img.size, (240, 160))
                            img.verify()
                        frames[path] = digest
        return frames

    def check_replay_saves(self, root, original, pier):
        for before, after in (
            ("agua-antigo", "a-pe"),
            ("a-pe", "agua-novo"),
            ("grama-antigo", "grama-novo"),
        ):
            source = original if before.endswith("-antigo") else root
            previous, current = self.read_save(root / f"{after}.sav")
            self.assertEqual(previous, self.read_save(source / f"{before}.sav")[1])
            # Posição, mapa e as 210 casas da câmera, sem exigir o mesmo relógio.
            _, expected = self.read_save(original / f"{after}.sav")
            self.assertEqual(current[1][:6], expected[1][:6])
            x, y = unpack_from("<hh", expected[1])
            camera = list(unpack_from("<210H", expected[1], 0x34))
            for u, word in enumerate(pier, start=7):
                if x - 7 <= u <= x + 7 and y - 7 <= 8 <= y + 6:
                    i = (8 - y + 7) * 15 + u - x + 7
                    self.assertEqual(camera[i], (word & 0x3FF) | 0x400)
                    camera[i] = word
            self.assertEqual(unpack_from("<210H", current[1], 0x34), tuple(camera))

    def test_pages_recusa_o_mapa_atual_se_so_a_hard_exibir_o_anterior(self):
        from tempfile import TemporaryDirectory
        from unittest.mock import patch

        import gen1_4_downloads
        import stage_pages

        cartridges = {ed: rom_at_layer(ROOT, ed, MOD.name) for ed in ("Normal", "Hard")}
        with (
            TemporaryDirectory() as tmp,
            patch.object(gen1_4_downloads, "LAYERS", (MOD.name,)),
        ):
            site = Path(tmp)
            (site / "games").mkdir()
            rows = []
            for ed in ("Normal", "Hard"):
                name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
                raw = cartridges[ed]
                # Fixar esta camada mesmo nas próximas versões da campanha.
                rows.append({"file": name, "max_national": 493})
                if ed == "Hard":
                    raw = build["parent"](raw, ed)
                rows[-1]["sha256"] = sha256(raw).hexdigest()
                (site / "games" / name).write_bytes(raw)
            with self.assertRaisesRegex(ValueError, "Atlas divergente.*Hard"):
                stage_pages.stage_gen1_4_chart(site, rows)
            self.assertFalse((site / "atlas-gen1-4.png").exists())
            self.assertFalse(any("atlas" in row for row in rows))
            (site / "games" / name).write_bytes(build["install"](raw, "Hard"))
            with self.assertRaisesRegex(ValueError, "ROM do site mudou"):
                stage_pages.stage_gen1_4_chart(site, rows)
            rows[-1]["sha256"] = sha256(
                (site / "games" / name).read_bytes()
            ).hexdigest()
            stage_pages.stage_gen1_4_chart(site, rows)
            self.assertEqual(
                (site / "atlas-gen1-4.png").read_bytes(),
                (MOD / "atlas.png").read_bytes(),
            )
            self.assertEqual(rows[0]["atlas"], rows[1]["atlas"])
