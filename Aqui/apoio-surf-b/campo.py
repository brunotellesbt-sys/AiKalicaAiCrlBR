"""Reproduzir as passagens de Surf da planilha da IA A nas duas edições."""

import csv
import ctypes
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys
from functools import lru_cache
from struct import unpack_from
from tempfile import TemporaryDirectory

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / "mods/hoenn/gen1-4-fire-emerald"
sys.path[:0] = [str(BASE), str(ROOT / "tools/hoenn"), str(ROOT / "tools/porymap")]
from campanha import Campaign, pointer

Run = run_path(str(BASE / "provar.py"))["FireRun"]
DIR = {"N": (64, 0, -1), "S": (128, 0, 1), "L": (16, 1, 0), "O": (32, -1, 0)}
REV = dict(zip("NSLO", "SNOL"))
WATER = {0x112B, 0x1170}


def short(name):
    return name.removeprefix("JourneyAtlas")


def rows():
    with (HERE.parent / "revisao-surf-a/divisas.tsv").open(encoding="utf8") as f:
        for a, d, b, o, e, p, r, s, t in list(csv.reader(f, delimiter="\t"))[1:]:
            yield short(a), d, short(b), int(o), int(e), int(p), r, s, t


class Atlas:
    def __init__(self, rom):
        self.g = Campaign(rom.read_bytes())
        self.ids = {short(n): k for k, n in self.g.names.items() if k in self.g.headers}

    @lru_cache(None)
    def grid(self, n):
        g = self.g
        l = g.layouts[g.lids[self.ids[n]]]
        w, h = unpack_from("<II", g.data, l)
        return list(
            zip(*[iter(unpack_from(f"<{w*h}H", g.data, pointer(g.data, l + 12)))] * w)
        )

    def contact(self, a, d, b, o):
        A, B = self.grid(a), self.grid(b)
        h, w, H, W = len(A), len(A[0]), len(B), len(B[0])
        horizontal = d in "NS"
        for i in range(
            max(0, o), min(w if horizontal else h, o + (W if horizontal else H))
        ):
            x, y, u, v = {
                "N": (i, 0, i - o, H - 1),
                "S": (i, h - 1, i - o, 0),
                "L": (w - 1, i, 0, i - o),
                "O": (0, i, W - 1, i - o),
            }[d]
            yield (x, y, u, v), A[y][x], B[v][u]

    def tests(self):
        seen = set()
        for name in (
            ["Scene%03d" % i for i in reversed(range(83))]
            + ["Sea334", "Sea040"]
            + ["Sea%03d" % i for i in reversed(range(600))]
        ):
            for a, d, b, o, e, p, r, s, t in lines:
                if a != name or (a, b, d) in seen or t != "—" or not p:
                    continue
                seen.update([(a, b, d), (b, a, REV[d])])
                cells = list(self.contact(a, d, b, o))
                assert len(cells) == e
                pairs = [q for q, i, j in cells if i in WATER and j in WATER]
                if not pairs:
                    continue
                # Alcançar a ponta mais distante da foto histórica.
                if s != "—":
                    hx, hy = map(int, s.split("→")[0].split(","))
                    q = max(pairs, key=lambda c: abs(c[0] - hx) + abs(c[1] - hy))
                else:
                    q = pairs[len(pairs) // 2]
                x, y, u, v = q
                yield f"{a}-{d}-{b}", [
                    (a, x, y, "inicio"),
                    (b, u, v, d),
                    (a, x, y, REV[d]),
                ]

    def landings(self):
        from contornos import beaches

        for i in reversed(range(83)):
            a = f"Scene{i:03d}"
            for j, (x, y, d, u, v) in enumerate(beaches(self.grid(a))):
                yield f"{a}-{j:02d}", [
                    (a, x, y, "inicio"),
                    (a, u, v, d, False),
                    (a, x, y, "surf-" + REV[d]),
                ]

    def walls(self):
        seen = set()
        for a, d, b, o, e, p, *_ in sorted(lines, reverse=True):
            if not a.startswith(("Scene", "Sea")) or p or (a, b) in seen:
                continue
            seen.add((b, a))
            if {a, b} == {"Coast04", "Sea412"}:
                continue  # coberta agora pelas seis travessias do reparo
            cells = list(self.contact(a, d, b, o))
            for src, dst, dr, axis in [(a, b, d, 0), (b, a, REV[d], 2)]:
                grid = self.grid(src)
                # Nos dois lados, aproximar a câmera até a água mais próxima da divisa.
                choices = []
                for q, _, _ in cells:
                    x, y = q[axis : axis + 2]
                    for v, row in enumerate(grid):
                        for u, t in enumerate(row):
                            if t in WATER:
                                choices.append((abs(x - u) + abs(y - v), u, v))
                if not choices:
                    continue
                distance, x, y = min(choices)
                start = (src, x, y, "inicio")
                steps = [start]
                if distance == 0:
                    steps.append((src, x, y, dr))
                yield f"{src}-{dr}-{dst}", steps


lines = list(rows())


class Field:
    def __init__(self, lib, rom, seed, tmp, folder, atlas):
        c = self.c = ctypes.CDLL(str(lib.resolve()))
        c.image.restype = ctypes.c_void_p
        c.read32.restype = ctypes.c_uint32
        self.folder, self.atlas = folder, atlas
        self.g = Run(c, rom, seed, tmp, 0x081A7A31)

    def state(self):
        return (
            *self.g.location(),
            *self.g.position(),
            bool(self.c.read8(0x02001560) & 8),
        )

    def check(self, action, n, x, y, surf, photo):
        g, c = self.g, self.c
        here = self.atlas.ids[n]
        if action == "inicio":
            try:
                g.warp(here, x, y)
            except AssertionError:
                c.frames(300, 0)
            c.write16(c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 500)
        elif action.startswith("surf-"):
            g.press(DIR[action[-1]][0], 2, 30)
            for _ in range(14):
                g.press(1, 2, 60)
                if self.state()[-1] and g.unlocked():
                    break
        else:
            old = self.state()
            for _ in range(2):
                g.press(DIR[action][0], 7, 46)
                if not g.unlocked():
                    c.frames(150, 0)
                if self.state() != old or not g.unlocked():
                    break
        if not g.unlocked():
            g.resume_walk()
        if photo:
            c.frames(180, 0)
            im = Image.frombytes(
                "RGBA", (240, 160), ctypes.string_at(c.image(), 240 * 160 * 4)
            )
            im.convert("RGB").save(self.folder / (photo + ".png"))
        actual = self.state()
        assert g.unlocked() and actual == (*here, x, y, surf), (
            action,
            n,
            x,
            y,
            surf,
            actual,
            photo,
        )
        return [action, n, *actual, photo]


def run(lib, ed, out, suite, roms=ROOT / "roms"):
    rom = roms / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    atlas = Atlas(rom)
    folder = out / ed / suite
    folder.mkdir(exist_ok=True, parents=True)
    meta = {
        "rom": sha256(atlas.g.data).hexdigest(),
        "bateria": sha256(seed.read_bytes()).hexdigest(),
    }
    with TemporaryDirectory() as tmp:
        field = Field(lib, rom, seed, Path(tmp), folder, atlas)
        try:
            from hoenn import routes
            from vistas import extra, small

            cases = {
                "atlas": atlas.tests,
                "praias": atlas.landings,
                "limites": atlas.walls,
                "hoenn": lambda: routes(atlas),
                "vistas": lambda: extra(atlas),
                "curtos": small,
            }[suite]
            for i, (name, steps) in enumerate(cases()):
                dst = folder / (name + ".json")
                if dst.exists() and json.loads(dst.read_text())["rom"] == meta["rom"]:
                    continue
                print(ed, i, name, flush=True)
                log = []
                if name == "Sea224-N-FourIsland_Frlg":
                    # Visita posterior (0x4186). A cena inicial move o jogador.
                    field.c.write16(field.c.read32(0x030052CC) + 0x2198 + 2 * 0x186, 1)
                for k, (n, x, y, action, *mode) in enumerate(steps):
                    log.append(
                        field.check(
                            action,
                            n,
                            x,
                            y,
                            mode[0] if mode else True,
                            name + "-" + str(k),
                        )
                    )
                dst.write_text(json.dumps(dict(meta, passos=log)))
        finally:
            field.c.stop()


if __name__ == "__main__":
    run(
        Path(sys.argv[1]),
        sys.argv[2],
        Path(sys.argv[3]),
        sys.argv[4],
        *map(Path, sys.argv[5:]),
    )
