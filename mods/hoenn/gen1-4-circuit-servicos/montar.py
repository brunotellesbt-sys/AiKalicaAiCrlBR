"""Circuit Town após o #341. Preparar registros e submeter os quarteirões e andares ao editor."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack, unpack_from
import subprocess, sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-circuit-atlas"
sys.path[:0] = [str(ROOT / "tools" / d) for d in ("porymap", "hoenn")]
from campanha import Campaign, pointer
from build_gen1_4_good_rod import address, half

street = run_path(str(HERE / "rua.py"))
ROUTE, NORTH, CENTER, LINK, MART, FLATS, DOORS = (
    street[k] for k in ("ROUTE", "NORTH", "CENTER", "LINK", "MART", "FLATS", "DOORS")
)
homes = run_path(str(HERE.parent / "gen1-4-cobertura/montar.py"))
grid, diff, warp = homes["grid"], homes["diff"], homes["warp"]
common = homes["common"]
TABLE = 0x153F000
CODE = 0x4EC380
FIRST = 432
# Guardar a grade e as plantas nas duas sobras da área multiboot desativada.
ROOMS = 0x1548300
EVENTS = 0x154BE00
PEOPLE = [
    (
        (20, 7, 4, "Every lamp down the hill\nruns on solar power."),
        (8, 2, 6, "I count the ships that\ncome in after dark."),
    ),
    (
        (29, 7, 4, "Bill taught me to store\na whole team on a PC."),
        (19, 2, 4, "The blue terminal outside\nworks even at night."),
    ),
    (
        (29, 12, 4, "I can see the two ponds\nfrom our window."),
        (8, 3, 6, "When it rains, the ponds\nlook like one big mirror."),
    ),
    (
        (19, 12, 4, "I make lunch for the crew\ndown at the harbor."),
        (20, 3, 5, "I can tell which ship it\nis just by its whistle."),
    ),
    (
        (8, 7, 4, "Dad fixes the solar panels\nby the cottage."),
        (29, 2, 6, "One loose wire knocked out\nall the lamps last week!"),
    ),
    (
        (20, 7, 4, "We trade stories with\npeople from the islands."),
        (19, 2, 4, "On clear nights we watch\nthe stars from up here."),
    ),
]


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def assemble():
    _, symbols = run_path(str(BASE / "montar.py"))["assemble"]()
    with TemporaryDirectory() as tmp:
        args = []
        for k in ("local", "gps", "salvar"):
            args.extend(["--defsym", f"base_{k}={symbols[k] + 0x8000001}"])
        subprocess.run(
            ["arm-none-eabi-as", *args, HERE / "local.s", "-o", "loc.o"],
            cwd=tmp,
            check=True,
        )
        subprocess.run(
            [
                "arm-none-eabi-objcopy",
                "-O",
                "binary",
                "-j",
                ".text",
                "loc.o",
                "loc.bin",
            ],
            cwd=tmp,
            check=True,
        )
        listing = subprocess.check_output(
            ["arm-none-eabi-nm", "-g", "loc.o"], cwd=tmp, text=True
        )
        addrs = {
            k: CODE + int(pos, 16)
            for pos, kind, k in (line.split() for line in listing.splitlines())
            if kind == "T"
        }
        return symbols, addrs, (Path(tmp) / "loc.bin").read_bytes()


def changes(g):
    for k in (ROUTE, NORTH, *FLATS):
        src = grid(g, k)
        if k == ROUTE:
            target = street["approach"](grid(g, k))
        elif k == NORTH:
            target = street["street"](grid(g, (37, 3)))
        else:
            target = street["flat"](FLATS.index(k), homes["planta"])
        yield g.lids[k], g.names[k], diff(src, target)


class Builder(homes["Builder"]):
    def __init__(self, src, assembled):
        self.src = src
        self.game = Campaign(src)
        self.rom = bytearray(src)
        self.head = dict(self.game.headers)
        self.pos = ROOMS
        self.limit = 0x1549000
        assert pointer(src, 0x1516C90 + 4 * 96) == TABLE
        assert not any(src[TABLE + 98 * 4 : TABLE + 108 * 4])
        assert not any(src[ROOMS : self.limit]) and not any(src[EVENTS:0x154CD00])
        old, new, code = assembled
        assert CODE + len(code) <= 0x4EC488 and not any(src[CODE : CODE + len(code)])
        self.write(CODE, code)
        for site, key in [
            (0x17AE96, "local"),
            (0x17AF06, "local"),
            (0x17AF96, "gps"),
            (0x19554E, "salvar"),
        ]:
            self.replace(
                site, common["call"](old[key], site), common["call"](new[key], site)
            )
        self.replace(0x51EE28, address(0x11D8461), address(new["vista"] | 1))

    def add(self, b):
        if self.pos + len(b) > self.limit:
            raise ValueError(f"Fim da reserva {self.pos:#x} + {len(b)}")
        start = self.pos
        self.pos += (len(b) + 3) & ~3
        self.write(start, b)
        return start

    def new_layout(self, k, lid, width, height, seed):
        assert lid not in self.game.layouts
        p = pointer(self.rom, self.head[k])
        r = self.src
        grid = self.add(half(seed) * (width * height))
        layout = self.add(
            pack("<II", width, height)
            + r[p + 8 : p + 12]
            + address(grid)
            + r[p + 16 : p + 28]
        )
        self.write(pointer(r, 0x9B5EC) + 4 * (lid - 1), address(layout))
        self.write(self.head[k], address(layout))
        self.write(self.head[k] + 18, half(lid))
        return grid

    def layout(self):
        for k, model in zip(
            [NORTH, CENTER, LINK, MART, *FLATS],
            [ROUTE, (41, 3), (41, 4), (41, 7)] + [(86, 0)] * 6,
            strict=True,
        ):
            h = self.head[model]
            self.head[k] = self.add(self.src[h : h + 28])
            self.write(TABLE + 4 * k[1], address(self.head[k]))
            self.write(self.head[k] + 20, bytes([125]))
        g = self.new_layout(NORTH, FIRST, street["W"], street["H"], 0x471)
        # Declarar o último bloco do banco ao abrir o editor, como na B1.
        self.write(g, half(0x73E))
        self.write(self.head[NORTH] + 23, bytes([2]))
        for i, k in enumerate(FLATS):
            self.new_layout(k, FIRST + 1 + i, 14, 9, 0x332C)
            self.write(self.head[k] + 24, bytes([1 + i % 3]))
        print("Fim das plantas", hex(self.pos), flush=True)
        self.pos = EVENTS
        self.limit = 0x154CD00
        old = pointer(self.src, 0x89F928)
        self.replace(
            0x89F928,
            address(old) + half(98),
            address(self.add(self.src[old : old + 196] + half(*([125] * 10))))
            + half(108),
        )

    def facades(self):
        bank = pointer(self.src, self.game.layouts[516] + 20)
        assert self.game.limits[516] == (640, 640, 186)
        tiles = pointer(self.src, bank + 12)
        attr = pointer(self.src, bank + 16)
        assert (tiles, attr) == (0x154A000, 0x154AC00)

        def original(mid):
            pos = tiles + (mid - 640) * 16
            return self.src[pos : pos + 16]

        for i, b in enumerate(street["walls"](original), 186):
            self.replace(tiles + i * 16, bytes(16), b)
            self.replace(attr + 4 * i, bytes(4), pack("<I", 0x20000000))

    def connections(self):
        # A rua norte é continuação a pé da praça. O recorte preserva os
        # números e coordenadas da Rota 25 até para partidas antigas.
        def link(k, records):
            self.write(
                self.head[k] + 12,
                address(
                    self.add(
                        pack("<I", len(records) // 12) + address(self.add(records))
                    )
                ),
            )

        prev = pointer(self.src, self.head[ROUTE] + 12)
        assert unpack_from("<I", self.src, prev)[0] == 1
        p = pointer(self.src, prev + 4)
        offset = street["OFFSET"]
        link(ROUTE, self.src[p : p + 12] + pack("<IiBBxx", 2, offset, *NORTH))
        link(NORTH, pack("<IiBBxx", 1, -offset, *ROUTE))
        self.events(NORTH, b"", b"".join(warp(x, 10, k, idx) for k, x, idx in DOORS))

    def recovery(self):
        # Estender sem renumerar os 42 pontos. O fluxo nativo de derrota
        # procura a coordenada externa e depois a enfermeira correspondente.
        for src, size, extra, refs in [
            (
                0x883490,
                336,
                pack("<BBHHxx", *NORTH, 14, 11),
                [0x15FCDC, 0x15FD18, 0x15FD64, 0x15FD78],
            ),
            (0x883340, 336, half(*CENTER, 7, 4), [0x15FE78]),
            (0x883314, 42, bytes([1]), [0x15FE1C, 0x15FE74]),
        ]:
            p = self.add(self.src[src : src + size] + extra)
            for ref in refs:
                self.replace(ref, address(src), address(p))
        for site, op in [
            (0x15FCBA, 0x282A),
            (0x15FCF6, 0x2A2A),
            (0x15FD2C, 0x2A2A),
            (0x15FD6C, 0x2B29),
            (0x15FE0E, 0x2829),
            (0x15FE32, 0x2829),
        ]:
            self.replace(site, half(op), half(op + 1))
        # Trocar só o comando setrespawn da cópia local. O atendimento e o
        # segundo andar continuam com as rotinas de Centro Pokémon de Kanto.
        p = pointer(self.src, self.head[41, 3] + 8)
        assert self.src[p + 11 : p + 15] == bytes.fromhex("9f1a0002")
        script = self.add(bytes.fromhex("9f2b0002"))
        self.write(
            self.head[CENTER] + 8,
            address(self.add(b"\x03" + address(script) + self.src[p + 5 : p + 11])),
        )

    def service(self, k, model, rewire):
        # Manter a orientação, o balcão, a equipe de atendimento, o PC e
        # as portas especiais. Reescrever só saídas e escadas desta filial.
        r = self.src
        p = pointer(r, self.head[model] + 4)
        q = pointer(r, p + 8)
        rows = bytearray(r[q : q + 8 * r[p + 1]])
        for idx, to, target in rewire:
            rows[idx * 8 + 5 : idx * 8 + 8] = bytes([target, to[1], to[0]])
        self.write(
            self.head[k] + 4,
            address(
                self.add(r[p : p + 8] + address(self.add(rows)) + r[p + 12 : p + 20])
            ),
        )

    def homes(self):
        for i, k in enumerate(FLATS):
            floor = i % 3
            people = b"".join(
                self.actor(j, gfx, (x, y), self.talk(text))
                for j, (gfx, x, y, text) in enumerate(PEOPLE[i], 1)
            )
            if floor == 0:
                steps = (
                    warp(3, 8, NORTH, 2 + i // 3)
                    + warp(4, 8, NORTH, 2 + i // 3)
                    + warp(3, 1, FLATS[i + 1], 0)
                )
            elif floor == 1:
                steps = warp(3, 1, FLATS[i - 1], 2) + warp(1, 1, FLATS[i + 1], 0)
            else:
                steps = warp(1, 1, FLATS[i - 1], 1)
            self.events(k, people, steps)

    def build(self):
        self.layout()
        self.facades()
        self.connections()
        self.recovery()
        self.service(
            CENTER, (41, 3), [(i, NORTH, 0) for i in range(3)] + [(3, LINK, 0)]
        )
        self.service(LINK, (41, 4), [(0, CENTER, 3)])
        self.service(MART, (41, 7), [(i, NORTH, 1) for i in range(3)])
        self.homes()
        print("Fim dos eventos", hex(self.pos), flush=True)
        return bytes(self.rom)


def build(base, out):
    import migrar
    from aplicar_edicoes import patch

    orig = migrar.pair(base)
    ref = json.loads((BASE / "manifest.json").read_bytes())
    assembled = assemble()
    prepared = {}
    for ed, d in orig.items():
        if sha256(d).hexdigest() != ref[ed]["rom_sha256"]:
            raise ValueError("Usar a base do #341")
        prepared[ed] = Builder(d, assembled).build()
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        folder = root / "editor"
        migrar.export(root / "base", orig)
        migrar.check_archive(root / "base", base / migrar.ARCHIVE.name)
        migrar.export(folder, prepared)
        paths = set()
        for lid, name, rows in changes(Campaign(prepared["Normal"])):
            common["edit"](folder, lid, name, rows)
            paths.add(f"data/layouts/J{lid}/map.bin")
        final = {ed: patch(d, folder, paths) for ed, d in prepared.items()}
        rebuilt = root / "final"
        migrar.export(rebuilt, final)
        if migrar.differences(rebuilt, folder):
            raise ValueError("Conferir a leitura do Porymap")
        before, after = migrar.files(root / "base"), migrar.files(rebuilt)
        assert before.keys() <= after.keys()
        changed = {
            k
            for k in after
            if k not in before or before[k].read_bytes() != after[k].read_bytes()
        }
        migrar.save_pair(out, orig, final, changed, rebuilt)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
