"""Regression evidence for the #257 coast and the *private* IA 3 experiment."""

from io import BytesIO
import json
from struct import unpack_from
import unittest
from zipfile import ZipFile

from PIL import Image
from test_cinnabar_route21 import scroll
from water_path_saves import ROOT, EDITIONS, PAYLOAD, digest, slots

FOLDER = ROOT / "Aqui/provas-gen1-4/ia3/rota114/piloto"
PILOT = {
    "Normal": "9977a49a2f2d19e1386c0a8beff84060ded34756b69a3530e1a247e70563bbf6",
    "Hard": "0d600f0a80f62b1499a9bcf352851fc698676944b501f649c4f7408a71c39674",
}
CONTROL = {
    "Normal": "422d4c6accda24f7b6a126e5893f7a059cdf2d4b5aa6cb09de31f05ec5be1719",
    "Hard": "de8534fe4dfc92d04d4a633e71e402f4199c432af24ea7af9f361f19f9d6b4a1",
}
RIVER = [0, 29, 0, 16]
MOUTH = [96, 7, 0, 39]
SOUTH = [0, 30, 0, 0]
GPS = {
    "rota115": [18, 77],
    "cinnabar": [33, 62],
    "volta-rota115": [17, 76],
    "volta-cinnabar": [17, 76],
}


def measure(frames, dy, highlight):
    """Follow the trees on the right and compare reef highlights on the left."""
    top = 57 if dy == -1 else 41
    motion, reef = [], []
    for raw in frames:
        f = Image.open(BytesIO(raw)).convert("RGB")
        if f.size != (240, 160):
            raise ValueError("frame")

        def trees(y):
            return f.crop((171, top + y, 229, top + y + 56)).tobytes()

        if not motion:
            origin = trees(0)
        options = [j for j in range(17) if trees(dy * j) == origin]
        if len(options) != 1:
            raise ValueError("ambiguous camera")
        motion.append(options[0])
        y = (88 if dy == -1 else 72) + dy * options[0]
        # Three rows of six whole rocks and the row of water above them.
        # The 126 light pixels belong to the rocks, independent of the waves.
        roi = f.crop((0, y - 16, 96, y + 48))
        mask = bytes(
            pixel == highlight
            for pixel in (
                roi.get_flattened_data() if hasattr(roi, "get_flattened_data") else roi.getdata()
            )
        )
        reef.append(
            digest(mask) == "0ba9c466e40529c0a542837b6f26676e24f77bb069c2aa9036b9398cbb372725"
        )
    if motion != sorted(motion) or set(motion) != set(range(0, 17, 2)):
        raise ValueError("incomplete pan")
    return reef


class Estuary(unittest.TestCase):
    def package(self, name, sha):
        p = FOLDER / (name + ".zip")
        self.assertEqual(digest(p.read_bytes()), sha)
        z = ZipFile(p)
        self.addCleanup(z.close)
        self.assertEqual(len(z.namelist()), len(set(z.namelist())))
        return z

    def battery(self, z, start, row, seed):
        self.assertEqual(digest(seed), row.get("seed") or row["source"])
        for filename, sha in row["files"].items():
            self.assertEqual(digest(z.read(start + filename)), sha)
        for label, (g, m, x, y, mode, k) in row["saves"].items():
            new = z.read(start + label + ".sav")
            backup, current = slots(new)
            self.assertEqual(backup, slots(seed)[1])
            self.assertEqual(unpack_from("<HHBB", current[1], PAYLOAD), (x, y, g, m))
            self.assertEqual(row["track"][k][:5], [g, m, x, y, mode])
            self.assertEqual(row["track"][k][:6], row["track"][k - 1][:6])
            seed = new
        return seed

    def test_public_coast_after_recess(self):
        z = self.package("base", "6a15409df274fed353bda59dba9dd4067a0fac6cfdc0ac799ad44c6c47f52418")
        parent = json.loads((ROOT / "mods/hoenn/gen1-4-recuo/manifest.json").read_bytes())
        for ed in EDITIONS:
            sha = parent[ed]["rom_sha256"]
            self.assertNotEqual(sha, PILOT[ed])
            r = json.loads(z.read(f"campo/{ed}/registro.json"))
            self.assertEqual(r["rom"], sha)
            for case, row in r["cases"].items():
                folder, name = (
                    ("costa-234", "37-40-base")
                    if case == "norte"
                    else ("fallarbor-234/rota114", case)
                )
                with ZipFile(ROOT / "Aqui/provas-ia2-gen1-4" / folder / "campo.zip") as old:
                    self.battery(z, f"campo/{ed}/{case}/", row, old.read(f"{ed}/{name}.sav"))
            north = r["cases"]["norte"]
            t = north["track"]
            self.assertEqual(t[0][:6], t[-1][:6])
            self.assertEqual(
                [r[5] for r in t if r[:4] in ([37, 8, 4, 15], [37, 8, 5, 15])],
                [0x112B, 0xF3F8, 0xF3F8, 0x112B],
            )
            self.assertEqual(len(north["steps"]), 126)
            seams = 0
            for i, (_, k) in enumerate(north["steps"], 1):
                a, b = t[k - 1], t[k]
                self.assertEqual(b[4], 8)
                if a[:2] != b[:2]:
                    scroll(lambda f: z.read(f"campo/{ed}/norte/" + f), i, a[:4], b[:4])
                    seams += 1
            self.assertEqual(seams, 16)
            for mode in ("sem", "com"):
                self.assertIn(
                    f"{ed}/{mode} – ValueError('Rota 114 (0,16) sem conexão a oeste')",
                    z.read("west.log").decode(),
                )
            ports = json.loads(z.read(f"ports/{ed}/registro.json"))
            self.assertEqual(ports["rom"], sha)
            for name, row in ports["ports"].items():
                states = {st["label"]: st for st in row["track"]}
                for label, expected in row["saves"].items():
                    data = z.read(f"ports/{ed}/{name}/{label}.sav")
                    self.assertEqual(digest(data), expected)
                    self.assertEqual(
                        unpack_from("<HHBB", slots(data)[1][1], PAYLOAD),
                        (*states[label]["xy"], *states[label]["map"]),
                    )
                if "Cinnabar" in name:
                    for key, mode, height in (("pe-apoio", 1, 3), ("surf-apoio", 8, 1)):
                        s = states[key]
                        self.assertEqual(
                            (s["xy"], s["word"], s["mode"], s["elevation"]),
                            ([8, 15], 0xF3F9, mode, height),
                        )
            sea = json.loads(z.read(f"replay/{ed}/resumo.json"))
            self.assertEqual(sea["rom"], sha)
            self.assertEqual(len(sea["cases"]), 12)
            with ZipFile(FOLDER.parent / "provas.zip") as old:
                for key, row in sea["cases"].items():
                    self.battery(z, f"replay/{ed}/{key}/", row, old.read(f"{ed}/{key}.sav"))
            self.assertEqual(len(sea["cases"]["mar/mar"]["steps"]), 624)

    def test_corner_in_both_directions(self):
        z = self.package(
            "camera", "7768b6dc8a16fb645f635ef4b536f530835c113b4bec541828b8ed76dc768431"
        )
        self.corner(z, (198, 189, 189), False)

    def test_turn_back_on_first_edited_square(self):
        z = self.package(
            "divisa", "c32d95dd16fc02b4673e6acdc93968019f0152b753ef848ca56c349cd3c503c5"
        )
        # Later recording, same pixel positions under the native dusk tint.
        self.corner(z, (198, 181, 181), True)

    def corner(self, z, highlight, local):
        with ZipFile(FOLDER / "campanha.zip") as tour:
            for ed in EDITIONS:
                for name, hashes in (("foz", PILOT), ("controle", CONTROL)):
                    prefix = f"{ed}/{name}/"
                    r = json.loads(z.read(prefix + "camera.json"))
                    self.assertEqual(r["rom"], hashes[ed])
                    self.assertEqual(r["seed"], digest(tour.read(f"{ed}/oeste/canal-75.sav")))
                    self.assertEqual(r["west"]["start"], MOUTH)
                    self.assertEqual(r["west"]["stop"], MOUTH)
                    self.assertEqual(r["west"]["key"], 32)
                    if local:
                        p = MOUTH
                        for event in r["events"]:
                            self.assertEqual(event["start"], p)
                            self.assertEqual(event["key"], 128 if p == MOUTH else 64)
                            p = event["stop"]
                            self.assertIn(p, [MOUTH, SOUTH])
                        self.assertEqual(p, MOUTH)
                    crossings = [e for e in r["events"] if e["start"][:2] != e["stop"][:2]]
                    self.assertEqual(len(crossings), 2)
                    for e, (a, b, key, dy) in zip(
                        crossings, [(MOUTH, SOUTH, 128, -1), (SOUTH, MOUTH, 64, 1)]
                    ):
                        self.assertEqual(
                            (e["start"], e["stop"], e["key"], e["held"], e["idle"]),
                            (a, b, key, 1, 89),
                        )
                        self.assertEqual(len(e["frames"]), 91)

                        def read(sha):
                            raw = z.read(prefix + sha + ".png")
                            self.assertEqual(digest(raw), sha)
                            return raw

                        reef = measure(map(read, e["frames"]), dy, highlight)
                        if name == "foz":
                            self.assertTrue(all(reef))
                        else:
                            self.assertEqual((reef[0], reef[-1]), (dy == 1, dy == -1))

    def walk(self, row):
        track = row["track"]
        buttons = row.get("buttons") or row["inputs"]
        path = []
        pos = track[0][:6]
        for key, i in row["steps"]:
            a, b = track[i - 1], track[i]
            self.assertEqual(a[:6], pos)
            self.assertEqual(b[4], 8)
            self.assertEqual(b[5] & 0xFC00, 0x1000)
            self.assertIn([dict(U=64, D=128, L=32, R=16)[key], 1, 5], buttons[a[-1] : b[-1]])
            if a[:2] == b[:2]:
                dx, dy = dict(L=(-1, 0), R=(1, 0), U=(0, -1), D=(0, 1))[key]
                self.assertEqual(b[2:4], [a[2] + dx, a[3] + dy])
            pos = b[:6]
            path.append([key, *pos])
        return path

    def compare_route(self, path):
        self.assertEqual(len(path), 1056)
        self.assertEqual(path[0][:5], ["L", 96, 7, 39, 16])
        self.assertEqual(path[75][:5], ["D", *SOUTH])
        self.assertEqual(path[115][1:5], [0, 30, 5, 35])
        self.assertEqual(path[231][1:5], RIVER)
        self.assertEqual(path[643][1:5], [37, 8, 9, 18])
        self.assertEqual(path[-1][1:5], RIVER)
        # Every command, map, (x,y), mode and full terrain word, independent of
        # RNG pauses, encounter count and the number of menu SAVEs.
        self.assertEqual(
            digest(json.dumps(path, separators=(",", ":")).encode()),
            "b1c857e750ad82f9e57eb35ea3069500dfbe6a58b5139c05b3aa24f142bc3300",
        )

    def check_chart(self, row, label, point, position):
        for zoom in (1, 2):
            key = f"{label}-atlas-{zoom}x"
            self.assertIn(key + ".png", row["files"])
            self.assertEqual(row["atlas"][key][:7], position + point + [zoom - 1])

    def test_campaign_both_parties_and_both_zooms(self):
        z = self.package(
            "campanha", "be8d07edec3564b1b00b591082af7ea61239b677799b82fd22410c27f47d3c34"
        )
        with ZipFile(ROOT / "Aqui/provas-ia2-gen1-4/fallarbor-234/rota114/campo.zip") as base:
            for ed in EDITIONS:
                for case in ("oeste", "volta"):
                    prefix = f"{ed}/{case}/"
                    row = json.loads(z.read(prefix + "viagem.json"))
                    self.assertEqual(row["rom"], PILOT[ed])
                    self.assertEqual(row["badges"], [255] * 3)
                    self.assertEqual(row["team"][0][0], 260)
                    self.assertEqual(127 in row["team"][0][2], case == "volta")
                    self.assertEqual(row["track"][0][:4], RIVER)
                    self.assertEqual(set(row["saves"]), {"canal-40", "canal-75", *GPS})
                    self.battery(z, prefix, row, base.read(f"{ed}/{case}.sav"))
                    path = self.walk(row)
                    self.compare_route(path)
                    self.assertEqual(
                        sum(a[1:3] != b[1:3] for a, b in zip([[None, *RIVER]] + path, path)), 42
                    )
                    for step, x in [
                        (1, 16),
                        (30, 16),
                        (40, 16),
                        (42, 17),
                        (45, 19),
                        (46, 20),
                        (48, 20),
                        (75, 20),
                        (76, 20),
                    ]:
                        self.check_chart(row, f"curva-{step}", [x, 76], path[step - 1][1:5])
                    for label, point in GPS.items():
                        self.check_chart(row, label, point, row["saves"][label][:4])

    def test_panorama_sizes(self):
        z = self.package(
            "panoramas", "221a03fe7fb967783463db29204cca61ab3c8bb56090623eddc968d3ecc616c3"
        )
        for ed in EDITIONS:
            for number, w, h in [
                ("96-7", 40, 40),
                ("0-29", 40, 80),
                ("0-30", 40, 80),
                ("37-8", 24, 20),
            ]:
                with Image.open(BytesIO(z.read(f"{ed}/mapas/{number}.png"))) as im:
                    self.assertEqual(im.size, (16 * w, 16 * h))
                    im.verify()

    def test_local_saves_zero_badges_with_and_without_waterfall(self):
        z = self.package(
            "local", "2fd3b9b203faa954acc8fa7a71b134eaa4ec97901dd800286c52f1565088e5d2"
        )
        with ZipFile(FOLDER.parent / "provas.zip") as old:
            for ed in EDITIONS:
                for case in ("sem", "com"):
                    seed = old.read(f"{ed}/{case}/rio.sav")
                    path = []
                    attempt = 0
                    reports = sorted(
                        f
                        for f in z.namelist()
                        if f.startswith(f"{ed}/{case}/") and f.endswith("/registro.json")
                    )
                    for filename in reports:
                        row = json.loads(z.read(filename))
                        self.assertEqual(row["rom"], PILOT[ed])
                        self.assertEqual((row["start"], row["attempt"]), (len(path), attempt))
                        self.assertEqual(row["team"][0][:2], [7, 5])
                        self.assertEqual(127 in row["team"][0][2], case == "com")
                        self.assertEqual(row["track"][0][:4], path[-1][1:5] if path else RIVER)
                        for g, m, x, y, mode, word, _ in row["track"]:
                            self.assertEqual((mode, word & 0xFC00), (8, 0x1000))
                            if [g, m] == [96, 7]:
                                self.assertTrue(0 <= x < 40 and 0 <= y < 40)
                            else:
                                self.assertIn(
                                    [g, m, x, y], [RIVER, [0, 29, 0, 17], [0, 29, 0, 18], SOUTH]
                                )
                        part = self.walk(row)
                        seed = self.battery(z, filename.rsplit("/", 1)[0] + "/", row, seed)
                        if row["status"] == "encontro":
                            self.assertFalse(row["saves"])
                            self.assertTrue(
                                any(name.endswith("-batalha.png") for name in row["files"])
                            )
                            attempt += 1
                            continue
                        self.assertEqual(row["status"], "salvo")
                        self.assertEqual(set(row["saves"]), {"local"})
                        self.assertEqual(len(part), 26)
                        path.extend(part)
                        attempt = 0
                        if len(path) in (78, 156):
                            self.check_chart(
                                row, "borda", [20 if len(path) == 78 else 17, 76], path[-1][1:5]
                            )
                    self.assertEqual((len(path), attempt), (156, 0))
                    self.assertEqual(path[2][1:], [0, 29, 0, 17, 8, 0x1170])
                    self.assertEqual(path[3][1:], [0, 29, 0, 18, 8, 0x1170])
                    self.assertEqual(path[77][1:], [*SOUTH, 8, 0x1123])
                    self.assertEqual(path[-1][1:5], RIVER)
                    self.assertEqual(
                        [p[1:] for p in path[78:]],
                        [p[1:] for p in reversed(path[:77])] + [[*RIVER, 8, 0x1189]],
                    )
