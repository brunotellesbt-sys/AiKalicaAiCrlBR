"""Foz da Rota 114. Verificações dos bytes, da geografia e das provas, sem abrir outros mapas."""

import json
import struct
import unittest
from collections import Counter
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from runpy import run_path
from zipfile import ZipFile

from atlas_surf_truth import reference_blue_pixels
from gen1_4_downloads import CURRENT
from PIL import Image
from water_path_saves import PAYLOAD, slots

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-foz"
PROOF = ROOT / "Aqui/provas-ia2-gen1-4/foz"
M = run_path(str(PACK / "montar.py"))
C = run_path(str(PROOF / "caminho_foz.py"))
META = json.loads((PACK / "manifest.json").read_bytes())
RIVER = C["RIVER"]


def digest(b):
    return sha256(b).hexdigest()


def position(p):
    g, n, x, y = p
    if p == RIVER:
        return 16, 76
    if (g, n) != (96, 7):
        return 16, 77
    first, second = (15, 32) if y <= 17 else (13, 17)
    return 14 + int(x >= first) + int(x >= second), 77


def pair():
    for ed, row in META.items():
        data = (ROOT / f"roms/Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes()
        if (
            ROOT / CURRENT != PACK / "manifest.json"
            and digest(data) != row["rom_sha256"]
        ):
            raise ValueError("Recuperar a camada da foz antes de conferir")
        yield ed, row, data


class Estuary(unittest.TestCase):
    def test_exact_patch_and_storage(self):
        iterator = run_path(str(ROOT / "Aqui/alerta-visual-234/ia1/grupos.py"))[
            "map_headers"
        ]
        for ed, row, rom in pair():
            self.assertEqual(digest(rom), row["rom_sha256"])
            base = M["parent"](rom, ed)
            self.assertEqual(digest(base), M["PARENT"][ed]["rom_sha256"])
            # O desenho do estojo do #263 fica intacto no par que vai ao jogador.
            self.assertEqual(rom[0x22E854:0x22EAA0], base[0x22E854:0x22EAA0])
            self.assertEqual(M["install"](base, ed), rom)
            with self.assertRaises(ValueError):
                M["install"](rom, ed)
            start = 0
            for a, b in row["writes"]:
                x, y = int(a, 16), int(b, 16)
                self.assertLessEqual(start, x)
                self.assertEqual(rom[start:x], base[start:x])
                start = y
            self.assertEqual(rom[start:], base[start:])
            self.assertEqual(sum(1 for _ in iterator(rom)), 2050)
            ptr = M["pointer"]
            table = ptr(rom, 0x9B5EC)
            self.assertEqual(table, 0x9E8B00)
            for addr in (0x1A546C, 0x1A6694, 0x1A6D70, 0x1A8190):
                self.assertEqual(ptr(rom, addr), table)
            self.assertEqual(
                rom[table : table + 7332], base[0x4DD74C : 0x4DD74C + 7332]
            )
            for offset in (0x17AA0C, 0x17ADFC, 0x17AEE8, 0x17AF5C, 0x17AF68, 0x17B17C):
                self.assertEqual(ptr(rom, offset), ptr(base, offset))
            self.assertEqual(rom[0x4E24C8:0x4E5DF8], base[0x9E6FE8:0x9EA918])
            self.assertEqual(rom[0x151292:0x151296], M["call"](0x4F3900))
            self.assertIn(struct.pack("<I", 0x084F3701), rom[0x4F3900:0x4F3A28])
            self.assertEqual(
                digest(rom[0x4F3900:0x4F3A28]),
                "cb6cf6511e1720914ca677c0f66ef4cf9a67f6e5378bd09d98cd88229aa76d53",
            )
            owner = ptr(rom, 0x89F928)
            self.assertEqual(
                rom[owner : owner + 18],
                base[0x4E24A4:0x4E24B2] + struct.pack("<HH", 30, 30),
            )
            self.assertEqual(struct.unpack_from("<I", rom, 0x89F92C)[0], 9)
            old, new = C["Coast"](base), C["Coast"](rom)
            for p in M["F"]["PORTS"]:
                self.assertEqual(old.word(p), 0x15F9)
                self.assertEqual(new.word(p), 0x1170)
            for room in [(0, 29), (92, 69)]:
                self.assertEqual(new.layout(*room)[3][:-1], old.layout(*room)[3])

    def test_blue_and_physical_connection(self):
        blue = reference_blue_pixels(PACK.parent / "gen1-4-lavender-lunar/mapa.png")
        for _, _, rom in pair():
            self.assertEqual(
                digest(rom[0x4F3B00:0x4F3B4C]),
                "3a52b7df1ff6f969ee88085a369173cdd18910696692cbf458bf5b7266f2bdef",
            )
            coast = C["Coast"](rom)
            routes, edges = C["paths"](coast)
            self.assertEqual((len(routes), len(edges)), (712, 2438))
            occupied = set()
            at = coast.pointer(0x17B174)
            for _, x, y, w, h in struct.iter_unpack("<HhhBB", rom[at : at + 8 * 533]):
                occupied.update(
                    (a, b) for a in range(x, x + w) for b in range(y, y + h)
                )
            pieces = {}
            wet = {RIVER, *M["F"]["PORTS"]}
            for n, (x, y, w, h) in enumerate(M["F"]["ROOMS"], 7):
                self.assertEqual(coast.layout(96, n)[:2], (w, h))
                for i in range(w):
                    for j in range(h):
                        self.assertNotIn((x + i, y + j), occupied)
                        occupied.add((x + i, y + j))
                        p = (96, n, i, j)
                        t = coast.word(p)
                        if t & 0xFC00 == 0x1000:
                            wet.add(p)
                        if t in M["F"]["ROCK"]:
                            pieces[p] = t
            self.assertEqual(set(routes), wet)
            self.assertEqual(len(pieces), 128)
            rebuilt = {
                (g, n, x + a, y + b): 0x748 + a + 8 * b
                for (g, n, x, y), t in pieces.items()
                if t == 0x748
                for a in (0, 1)
                for b in (0, 1)
            }
            self.assertEqual(rebuilt, pieces)
            centers = Counter(position(p) for p in wet if p != RIVER)
            self.assertEqual(centers, {(14, 77): 142, (15, 77): 165, (16, 77): 404})
            self.assertTrue(set(centers) <= blue)
            for x, y in centers:
                self.assertEqual(rom[0x9098B4 + 2 * y * 224 + x] & 15, 2)
            for p, key, q in edges:
                _, dx, dy = C["DIRECTION"][key]
                x, y = position(p)
                self.assertIn(position(q), [(x, y), (x + dx, y + dy)])
            for y in (16, 17, 18):
                self.assertEqual(
                    struct.unpack_from("<BB", rom, 0x94901E + y * 80),
                    position((0, 29, 0, y)),
                )

    def test_edited_trips(self):
        with (
            ZipFile(PROOF / "provas.zip") as z,
            ZipFile(ROOT / "Aqui/provas-gen1-4/ia3/rota114/provas.zip") as seeds,
        ):
            for ed, row, rom in pair():
                coast = C["Coast"](rom)
                borders = set()
                for case, lane, length in [("sem", 3, 252), ("com", 4, 294)]:
                    route = C["route"](coast, lane)
                    self.assertEqual(len(route), length)
                    pos = RIVER
                    cursor = cycles = 0
                    seed = seeds.read(f"{ed}/{case}/rio.sav")
                    names = sorted(
                        i
                        for i in z.namelist()
                        if i.startswith(f"{ed}/{case}/")
                        and i.endswith("/registro.json")
                    )
                    for file in names:
                        rec = json.loads(z.read(file))
                        path = file[: -len("registro.json")]
                        self.assertEqual(rec["rom"], row["rom_sha256"])
                        self.assertEqual(rec["start"], cursor)
                        self.assertEqual(rec["seed"], digest(seed))
                        self.assertEqual(rec["track"][0][:4], list(pos))
                        self.assertEqual(127 in rec["team"][0][2], case == "com")
                        for g, n, x, y, m, t, _ in rec["track"]:
                            self.assertTrue(C["edited"]((g, n, x, y)))
                            self.assertEqual((m, t), (8, coast.word((g, n, x, y))))
                        for name, h in rec["files"].items():
                            self.assertEqual(digest(z.read(path + name)), h)
                        if rec["status"] == "encontro":
                            self.assertFalse(rec["saves"])
                            continue
                        self.assertEqual(rec["status"], "salvo")
                        for key, idx in rec["steps"]:
                            self.assertEqual(key, route[cursor])
                            dest = coast.step(pos, key)
                            self.assertEqual(rec["track"][idx][:4], list(dest))
                            if pos[:2] != dest[:2]:
                                borders.add((pos, dest))
                            pos = dest
                            cursor += 1
                        self.assertEqual(rec["saves"]["local"][:5], [*pos, 8])
                        new = z.read(path + "local.sav")
                        old, now = slots(new)
                        self.assertEqual(old, slots(seed)[1])
                        self.assertEqual(
                            struct.unpack_from("<hhBB", now[1], PAYLOAD),
                            (*pos[2:], *pos[:2]),
                        )
                        for zoom in (1, 2):
                            label = f"atlas-atlas-{zoom}x"
                            *where, a, b, scale, left, top = rec["atlas"][label]
                            self.assertEqual(where, list(pos))
                            self.assertEqual((a, b, scale), (*position(pos), zoom - 1))
                            with Image.open(
                                BytesIO(z.read(path + label + ".png"))
                            ) as pic:
                                self.assertEqual(
                                    pic.convert("RGB").getpixel(
                                        (8 + zoom * (a - left), 24 + zoom * (b - top))
                                    ),
                                    (0, 255, 255),
                                )
                        cycles += 1
                        seed = new
                    self.assertEqual((pos, cursor, cycles), (RIVER, length, 12))
                self.assertEqual(len(borders), 22)
                self.assertTrue(all((b, a) in borders for a, b in borders))
                self.assertTrue(
                    all(any(a == p for a, b in borders) for p in M["F"]["PORTS"])
                )

    def test_estuary_encounters_and_saves(self):
        with ZipFile(PROOF / "pesca.zip") as z, ZipFile(PROOF / "provas.zip") as seeds:
            for ed, row in META.items():
                report = json.loads(z.read(f"{ed}/resultados.json"))
                self.assertEqual(report["rom"], row["rom_sha256"])
                for number, count in [(7, 563), (8, 142)]:
                    room = report["salas"][str(number)]
                    seed = seeds.read(room["origem"])
                    self.assertEqual(digest(seed), room["sha"])
                    self.assertEqual(room["agua"], count)
                    for phase, expected in [
                        (0, {"170"}),
                        (6, {"170", "171"}),
                        (12, {"171"}),
                    ]:
                        for method in (1, 3):
                            rolls = room["sorteios"][f"{phase}-{method}"]
                            self.assertEqual(set(rolls), expected)
                            self.assertEqual(sum(rolls.values()), 48)
                    for item in (0, 709, 710, 711):
                        record = room["capturas"][str(item)]
                        self.assertEqual(record["especie"], 171 if item == 711 else 170)
                        path = f"{ed}/96-{number}/{item}/"
                        save = z.read(path + "captura.sav")
                        self.assertEqual(digest(save), record["save"])
                        old, current = slots(save)
                        self.assertEqual(old, slots(seed)[1])
                        mid, x, y, mode = record["posicao"]
                        self.assertEqual((mid, mode), (0x6000 + number, 8))
                        self.assertEqual(
                            struct.unpack_from("<hhBB", current[1], PAYLOAD),
                            (x, y, 96, number),
                        )
                        for label in ("inicio", "batalha", "captura", "continue"):
                            self.assertEqual(
                                digest(z.read(path + label + ".png")),
                                record["imagens"][label],
                            )
                for species in (170, 171):
                    dex = report["area"][str(species)]
                    self.assertEqual(dex["passos_zoom"], 2 * dex["registros"])
                    (marker,) = dex["mapas"]
                    self.assertEqual(marker[:3], [29, 26, 71])
                    with Image.open(
                        BytesIO(z.read(f"{ed}/campanha-{species}-mapa-29.png"))
                    ) as pic:
                        self.assertEqual(
                            pic.convert("RGB").getpixel(tuple(marker[-2:])),
                            (255, 214, 33),
                        )

    def test_continue_only_replaces_obsolete_cells(self):
        import ctypes
        import subprocess
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as tmp:
            lib = Path(tmp) / "view.so"
            subprocess.run(
                [
                    "cc",
                    "-Wall",
                    "-Werror",
                    "-fPIC",
                    "-shared",
                    PACK / "continuar.c",
                    "-o",
                    lib,
                ],
                check=True,
            )
            refresh = ctypes.CDLL(str(lib)).refresh
            refresh.argtypes = [ctypes.POINTER(ctypes.c_uint16)] * 2
            refresh.restype = None
            full, channel = M["F"]["terrain"]()
            count = len(full) + len(channel)
            maps = (ctypes.c_uint16 * count)(*full, *channel)
            # Janelas sintéticas com marcadores de guarda antes e depois da grade.
            for g, n, x0, y0 in [
                C["RIVER"],
                *M["F"]["PORTS"],
                (96, 7, 31, 18),
                (96, 8, 3, 7),
            ]:
                for word in [0x03FF, 0x15F9, 0x1170, 0x748, 0x8888]:
                    cells = (
                        [x0, y0, g + 256 * n]
                        + [0xFACE] * 23
                        + [word] * 210
                        + [0xBEEF] * 16
                    )
                    expected = cells[:]
                    for i in range(210):
                        x, y = x0 - 7 + i % 15, y0 - 7 + i // 15
                        if word == 0x15F9 and (g, n, x, y) in M["F"]["PORTS"]:
                            expected[26 + i] = 0x1170
                        if word == 0x03FF:
                            if g == 0 and -63 <= x < 0 and 8 <= y < 40:
                                expected[26 + i] = full[(y - 8) * 63 + x + 63]
                            if g == 92 and 1 <= x <= 7 and -31 <= y < 0:
                                expected[26 + i] = channel[(y + 31) * 7 + x - 1]
                    buf = (ctypes.c_uint16 * len(cells))(*cells)
                    for _ in range(2):
                        refresh(buf, maps)
                        self.assertEqual(list(buf), expected)
