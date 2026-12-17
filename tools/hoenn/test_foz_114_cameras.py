"""As três divisas editadas do #264, com as baterias de 24 insígnias."""

import json
import shutil
import unittest
from collections import Counter
from functools import lru_cache
from io import BytesIO
from runpy import run_path
from struct import unpack_from
from zipfile import ZipFile

from PIL import Image, ImageChops
from test_gen1_4_foz import RIVER, ROOT, C, digest, pair, position
from water_path_saves import PAYLOAD, slots

PACK = ROOT / "mods/hoenn/gen1-4-camera-114"
PROOF = ROOT / "Aqui/provas-gen1-4/ia3/rota114/divisas"
SEEDS = ROOT / "Aqui/provas-ia2-gen1-4/fallarbor-234/rota114/campo.zip"
M = run_path(str(PACK / "montar.py"))
META = json.loads((PACK / "manifest.json").read_bytes())
CODE = "ee36f0208bf7c8c3972090f0b825e82d452d846958bf1223f0aadf96348dd18a"
DELTA = {"L": (1, 0), "R": (-1, 0), "D": (0, -1), "U": (0, 1)}
BUTTONS = {"U": 64, "D": 128, "L": 32, "R": 16}


def frame(archive, record, name):
    with Image.open(
        BytesIO(archive.read("blobs/" + record["files"][name + ".png"]))
    ) as img:
        if (img.format, img.size) != ("PNG", (240, 160)):
            raise ValueError(name)
        return img.convert("RGB")


@lru_cache(maxsize=1024)
def pixels(words, water, palette, foam, reef):
    """Reproduzir os bancos 4 e 5 com a VRAM e a paleta RGB555 da captura."""
    banks = {
        0x1C6: bytes.fromhex(water),
        0x1D2: bytes.fromhex(foam),
        0x1F8: bytes.fromhex(reef),
    }
    pal = bytes.fromhex(palette)
    out = bytearray(16 * 16 * 3)
    for n, word in enumerate(words):
        if not word:
            continue
        if word & 0xC00 or word >> 12 not in (4, 5):
            raise ValueError("Atributos inesperados")
        t = word & 1023
        base = max(v for v in banks if v <= t)
        data = banks[base][32 * (t - base) :][:32]
        for j in range(64):
            index = (data[j // 2] >> (4 * (j & 1))) & 15
            if index:
                value = unpack_from("<H", pal, 32 * (word >> 12) + 2 * index)[0]
                x, y = 8 * (n % 2) + j % 8, 8 * ((n // 2) % 2) + j // 8
                i = 3 * (16 * y + x)
                for channel in range(3):
                    v = value >> (channel * 5) & 31
                    out[i + channel] = (v << 3) | (v >> 2)
    return bytes(out)


def compare_scroll(screen, label, key, origin, dest, refs):
    # Referências assimétricas. Escarpa da margem, canto da praia ou rocha do canal.
    dx, dy = DELTA[key]
    if dx:
        box = (35, 4, 95, 35) if key == "L" else (51, 4, 111, 35)
    elif 92 in (origin[0], dest[0]):
        x = 112 - 16 * (origin[2] - int(key == "U"))
        y = 24 if key == "D" else 8
        box = x + 5, y + 5, x + 27, y + 24
    else:
        x = 112 + 16 * (8 - (origin[2] - 16 * int(key == "D")))
        box = x, 44, x + 16, 112
    anchors = {pic.crop(box).tobytes() for pic in refs}
    shifts = []
    for tag in ["antes", *(f"quadro-{n:02}" for n in range(9, 39, 3)), "depois"]:
        img = screen(f"{label}-{tag}")
        matches = [
            i
            for i in range(17)
            if img.crop(
                tuple(v + i * d for v, d in zip(box, (dx, dy, dx, dy)))
            ).tobytes()
            in anchors
        ]
        if len(matches) != 1:
            raise ValueError((label, tag, origin, matches))
        shifts.append(matches[0])
    if (
        shifts[0] != 0
        or shifts[-1] != 16
        or shifts != sorted(shifts)
        or len(set(shifts)) < 3
    ):
        raise ValueError((label, origin, shifts))


class EstuaryCameras(unittest.TestCase):
    def test_only_undefined_corner_lookup_changes(self):
        instructions = json.loads((PROOF / "instrucoes.json").read_bytes())
        if shutil.which("arm-none-eabi-as") and shutil.which("arm-none-eabi-objcopy"):
            self.assertEqual(digest(M["assemble"]()), CODE)
        for ed, row, old in pair():
            rom = (ROOT / f"roms/Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes()
            self.assertEqual(digest(rom), META[ed]["rom_sha256"])
            self.assertEqual(row["rom_sha256"], META[ed]["parent_sha256"])
            self.assertEqual(M["parent"](rom, ed), old)
            self.assertEqual(M["install"](old, ed), rom)
            with self.assertRaises(ValueError):
                M["install"](rom, ed)
            code = rom[0x4F3B50:0x4F3B90]
            self.assertEqual(digest(code), CODE)
            self.assertEqual(M["patch"](old, ed, code), rom)
            self.assertEqual(rom[0x151786:0x15178A], M["call"](0x4F3B50, 0x151786))
            for a, b in [(0, 0x151786), (0x15178A, 0x4F3B50), (0x4F3B90, len(old))]:
                self.assertEqual(rom[a:b], old[a:b])
            self.assertEqual(
                instructions[ed],
                {
                    "rom": digest(rom),
                    "queries": 1980,
                    "projected": [[x, y] for y in range(32, 38) for x in range(-7, -2)],
                },
            )

    def check_views(self, coast, rec):
        self.assertEqual(len(rec["views"]), len(rec["track"]))
        for entry, view in zip(rec["track"], rec["views"]):
            pos = tuple(entry[:4])
            g, m, _x, _y = pos
            self.assertTrue(C["edited"](pos))
            self.assertEqual(entry[4:6], [8, coast.word(pos)])
            head = coast.pointer(coast.pointer(0x1516C90 + 4 * g) + 4 * m)
            layout = coast.pointer(head)
            banks = unpack_from("<II", coast.data, layout + 16)
            neighbors = {}
            for key in BUTTONS:
                other = coast.adjacent(pos, key)
                if C["edited"](other) and pos[:2] != other[:2]:
                    neighbors[key] = coast.word(other)
            self.assertEqual(view, [0x08000000 + layout, *banks, neighbors])

    def check_border(self, screen, label, phases, key, origin, dest, coast, old):
        a, b = (phases[label + "-" + s] for s in ("entrada", "saida"))
        self.assertEqual(len(a), 8)
        self.assertEqual(a.keys(), b.keys())
        dx, dy = (16 * v for v in DELTA[key])
        overlap = max(0, -dx), max(0, -dy), min(240, 240 - dx), min(160, 160 - dy)
        south = 92 in (origin[0], dest[0])
        if old and not south:
            return
        refs = []
        for phase in a:
            first, second = a[phase], b[phase]
            for sample in (first, second):
                self.assertEqual(digest(bytes.fromhex(sample[1])), phase)
            self.assertEqual(first[2][4 * 64 : 6 * 64], second[2][4 * 64 : 6 * 64])
            before, after = screen(first[0]), screen(second[0])
            refs.append(before)
            diff = ImageChops.difference(before, ImageChops.offset(after, -dx, -dy))
            # O sprite e a prancha ficam centrados enquanto o cenário se desloca.
            diff.paste(
                0,
                (
                    min(96, 96 - dx),
                    min(40, 40 - dy),
                    max(144, 144 - dx),
                    max(104, 104 - dy),
                ),
            )
            if old:
                # O controle negativo deve reproduzir o bloco indevido em todas as fases.
                col = origin[2] - int(key == "U")
                self.assertEqual(
                    diff.crop(overlap).getbbox(), (4, 92, 76 - 16 * col, 144)
                )
                continue

            def match(pic, sample, x, y, mid):
                words = unpack_from(
                    "<8H", coast.data, coast.pointer(0x10B9050 + 12) + 16 * mid
                )
                expected = pixels(words, *sample[1:])
                h = min(16, 160 - y)
                self.assertEqual(
                    pic.crop((x, y, x + 16, y + h)).tobytes(),
                    expected[: h * 48],
                    (origin, x, y, mid),
                )

            if south:
                # A antiga mancha no canto esquerdo deve ser água animada nas duas vistas.
                y = 104 if key == "D" else 88
                match(before, first, 0, y, 0x170)
                match(after, second, 0, y + dy, 0x170)
            elif not dx:
                # A espuma usa outro relógio. Conferir os pixels de cada lado
                # separadamente antes de comparar a área restante.
                x = 112 + 16 * (7 - (origin[2] - 16 * int(key == "D")))
                y = 88 if key == "D" else 72
                for j in range(5):
                    mid = 0x123 if j else 0x145
                    match(before, first, x, y + 16 * j, mid)
                    match(after, second, x, y + 16 * j + dy, mid)
                diff.paste(0, (x, y, x + 16, 160))
            self.assertIsNone(diff.crop(overlap).getbbox(), (origin, phase))
        if not old:
            compare_scroll(screen, label, key, origin, dest, refs)

    def check_chart(self, screen, rec, pos):
        self.assertEqual(len(rec["atlas"]), 2)
        for zoom in (1, 2):
            label = f"atlas-atlas-{zoom}x"
            *where, u, v, s, left, top = rec["atlas"][label]
            self.assertEqual(where, list(pos))
            self.assertEqual((u, v, s), (*position(pos), zoom - 1))
            img = screen(label)
            px, py = 8 + zoom * (u - left), 24 + zoom * (v - top)
            self.assertEqual(img.getpixel((px, py)), (0, 255, 255))
            self.assertEqual(img.getpixel((px - 3, py)), (255, 33, 33))

    def check_trip(self, z, old, ed, case, seed, rom):
        coast = C["Coast"](rom)
        lane = 3 if case == "oeste" else 4
        path = C["route"](coast, lane)
        self.assertEqual(len(path), 252 if lane == 3 else 294)
        pos = RIVER
        cursor = attempt = cycles = 0
        crossings = Counter()
        party = run_path(str(ROOT / "Aqui/ia6-kanto/golpes-rivais/partidas.py"))[
            "party"
        ]
        identity = digest(rom)
        names = sorted(
            n
            for n in z.namelist()
            if n.startswith(f"{ed}/{case}/") and n.endswith("/registro.json")
        )
        for name in names:
            self.assertEqual(
                name, f"{ed}/{case}/{cursor:03}-{attempt:02}/registro.json"
            )
            rec = json.loads(z.read(name))
            self.assertEqual((rec["start"], rec["attempt"]), (cursor, attempt))
            self.assertEqual((rec["seed"], rec["rom"]), (digest(seed), identity))
            self.assertEqual(rec["badges"], [255] * 3)
            start = PAYLOAD + 0x238
            old_party = slots(seed)[1][1][start : start + 600]
            self.assertEqual(rec["team"], list(map(list, party(old_party))))
            self.check_views(coast, rec)

            def screen(label, record=rec):
                return frame(z, record, label)

            track = rec["track"]
            self.assertEqual(track[0][:4], list(pos))
            self.assertEqual(rec["inputs"][0], [0, 1, 20 + 17 * attempt])
            phases = set()
            point = pos
            for n, (key, index) in enumerate(rec["steps"], 1):
                self.assertEqual((key, index), (path[cursor + n - 1], n))
                self.assertIn(
                    [BUTTONS[key], 1, 5], rec["inputs"][track[n - 1][-1] : track[n][-1]]
                )
                dest = coast.step(point, key)
                self.assertEqual(track[n][:4], list(dest))
                if point[:2] != dest[:2]:
                    label = f"passo-{n:03}"
                    phases.update([label + "-entrada", label + "-saida"])
                    self.check_border(
                        screen, label, rec["phases"], key, point, dest, coast, old
                    )
                    crossings[point, dest] += 1
                point = dest
            self.assertEqual(set(rec["phases"]), phases)
            count = len(rec["steps"])
            if rec["status"] == "encontro":
                self.assertFalse(rec["saves"] or rec["atlas"])
                self.assertEqual(len(track), count + 1)
                screen(f"passo-{count + 1:03}-batalha")
                attempt += 1
                continue
            self.assertEqual(rec["status"], "salvo")
            self.assertGreater(count, 0)
            cursor += count
            attempt = 0
            cycles += 1
            pos = point
            if cursor == len(path) // 2:
                self.assertEqual(pos, (92, 69, lane, 0))
            self.assertEqual(len(track), count + 4)
            for entry in track[-3:]:
                self.assertEqual(entry[:4], list(pos))
            self.assertEqual(rec["saves"], {"local": [*pos, 8, len(track) - 1]})
            new = z.read("blobs/" + rec["files"]["local.sav"])
            backup, active = slots(new)
            self.assertEqual(backup, slots(seed)[1])
            self.assertEqual(
                unpack_from("<hhBB", active[1], PAYLOAD), (*pos[2:], *pos[:2])
            )
            # A caminhada pode aumentar a amizade. Conferir os dados cifrados
            # de cada membro e o checksum, inclusive quando isso acontece.
            new_party = active[1][start : start + 600]
            party(new_party)
            for offset in range(0, 600, 100):
                a, b = (
                    old_party[offset : offset + 100],
                    new_party[offset : offset + 100],
                )
                if a == b:
                    continue
                pid, owner = unpack_from("<II", a)
                idx = 32 + 12 * int("000000112323112323112323"[pid % 24]) + 9
                mask = ((pid ^ owner) >> 8) & 255
                self.assertEqual((b[idx] ^ mask) - (a[idx] ^ mask), 1)
                self.assertEqual(
                    a[:28] + a[30:idx] + a[idx + 1 :], b[:28] + b[30:idx] + b[idx + 1 :]
                )
            seed = new
            self.check_chart(screen, rec, pos)
            for tag in ("inicio", "local-antes", "local-continue"):
                screen(tag)
        self.assertEqual(
            (cursor, cycles, pos, attempt),
            (len(path), 22 if lane == 3 else 24, RIVER, 0),
        )
        return crossings

    def check_release(self, old):
        archive = PROOF / ("antes.zip" if old else "depois.zip")
        self.assertEqual(
            digest(archive.read_bytes()),
            "78737002875bf48a1b553b4528e61017f4e274bd5b766ba298d6b97b6ea2aa77"
            if old
            else "c44e95368bd3efc3112244dbb3e619e66d2e1da608670ccbb0fed63390169a5a",
        )
        self.assertEqual(
            digest(SEEDS.read_bytes()),
            "e0bdc7da9eaf1d5cb41b92efcfef9e5fa515b051f63b2c5779e9c67f6ea3fa96",
        )
        with ZipFile(archive) as z, ZipFile(SEEDS) as seeds:
            self.assertEqual(len(z.namelist()), len(set(z.namelist())))
            for name in z.namelist():
                if name.startswith("blobs/"):
                    self.assertEqual(name, "blobs/" + digest(z.read(name)))
            for ed, _, parent in pair():
                rom = (
                    parent
                    if old
                    else (ROOT / f"roms/Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes()
                )
                borders = Counter()
                for case in ("oeste", "volta"):
                    with self.subTest(ed=ed, case=case):
                        borders += self.check_trip(
                            z, old, ed, case, seeds.read(f"{ed}/{case}.sav"), rom
                        )
                self.assertEqual((len(borders), sum(borders.values())), (22, 40))
                for (a, b), n in borders.items():
                    self.assertEqual(borders[b, a], n)

    def test_original_south_reef_pops_in_both_directions(self):
        self.check_release(True)

    def test_scroll_animations_gps_and_cold_saves(self):
        self.check_release(False)

    def test_continue_from_published_channel_without_moving(self):
        path = PROOF / "legado.zip"
        self.assertEqual(
            digest(path.read_bytes()),
            "054b0cb75cb49c7e5797e1d29e316876a3cde3478b45edb5af24d4c277a4355b",
        )
        with ZipFile(PROOF / "antes.zip") as old, ZipFile(path) as z:
            for ed in ("Normal", "Hard"):
                rom = (ROOT / f"roms/Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes()
                coast = C["Coast"](rom)
                for case in (
                    "oeste/107-00",
                    "oeste/121-00",
                    "volta/140-00",
                    "volta/154-00",
                ):
                    name = f"{ed}/{case}/registro.json"
                    past = json.loads(old.read(name))
                    rec = json.loads(z.read(name))
                    seed = old.read("blobs/" + past["files"]["local.sav"])
                    self.assertEqual(rec["seed"], digest(seed))
                    self.assertEqual(rec["rom"], digest(rom))
                    self.assertEqual(rec["badges"], [255] * 3)
                    pos = past["saves"]["local"][:4]
                    self.assertIn(pos, ([96, 8, 2, 30], [92, 69, 3, 0], [92, 69, 4, 0]))
                    self.assertEqual(rec["saves"], {"local": [*pos, 8, 2]})
                    self.check_views(coast, rec)
                    self.assertEqual([t[:4] for t in rec["track"]], [pos] * 4)
                    data = z.read("blobs/" + rec["files"]["local.sav"])
                    backup, current = slots(data)
                    self.assertEqual(backup, slots(seed)[1])
                    start = PAYLOAD + 0x238
                    self.assertEqual(
                        backup[1][start : start + 600], current[1][start : start + 600]
                    )
                    self.assertEqual(
                        unpack_from("<hhBB", current[1], PAYLOAD), (*pos[2:], *pos[:2])
                    )
                    self.assertEqual(
                        frame(z, rec, "entrada").tobytes(),
                        frame(z, rec, "retomada").tobytes(),
                    )

    def test_stationary_or_reversed_scroll_is_rejected(self):
        with ZipFile(PROOF / "depois.zip") as z:
            rec = json.loads(z.read("Normal/oeste/121-00/registro.json"))
            label = "passo-001"
            refs = [
                frame(z, rec, row[0])
                for row in rec["phases"][label + "-entrada"].values()
            ]

            def check(screen):
                compare_scroll(screen, label, "D", (96, 8, 2, 30), (92, 69, 3, 0), refs)

            check(lambda name: frame(z, rec, name))
            with self.assertRaises(ValueError):
                check(lambda name: frame(z, rec, label + "-antes"))
            with self.assertRaises(ValueError):
                check(
                    lambda name: frame(
                        z, rec, label + "-antes" if name.endswith("-30") else name
                    )
                )
