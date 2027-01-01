"""Quatro pisos da residência de Blaine e mudança do Mart via Porymap."""
import json
import sys
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from struct import pack, pack_into, unpack_from
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / "tools/hoenn"), str(ROOT / "tools/porymap")]
from build_gen1_4_good_rod import EventScripts, address, half
from campanha import Campaign, pointer, terrain
from planta_blaine import TOWN, FLOORS, LAYOUTS, MART, MART_CORNERS, DOOR, street, floor
from moveis import bancos

common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
TABLE = 0x153F000
START = 0x1545060
LIMIT = 0x1546000
# arm-none-eabi-as retomar.s -o ret.o && arm-none-eabi-objcopy -O binary -j .text ret.o ret.bin
RESUME = bytes.fromhex("""
    10 b5 29 4b 00 f0 4f f8 00 28 4a d1 27 4c 24 68
    a1 88 27 4a 91 42 17 d0 26 4a 91 42 41 d1 26 49
    62 5c 34 2a 06 d0 60 31 62 5c 34 2a 39 d1 23 88
    64 88 06 e0 23 88 64 88 07 2b 02 d1 04 2c 00 d1
    01 34 60 20 35 21 23 e0 1c 49 62 5c 11 2a 28 d1
    23 88 64 88 25 20 08 21 10 2b 19 d3 16 2b 17 d8
    0f 2c 06 d3 10 2c 11 d9 11 2c 11 d1 15 2b 0f d8
    0c e0 11 2b 0c d3 15 2b 0a d8 0e 2c 04 d0 08 2c
    06 d3 0b 2c 04 d8 01 e0 15 2b 01 d0 0e 23 0c 24
    00 22 01 3a 82 b0 00 94 09 4c 00 f0 03 f8 02 b0
    01 20 10 bd 20 47 18 47 9d 75 54 09 cc 52 00 03
    25 08 00 00 60 35 00 00 31 18 00 00 6a 18 00 00
    5d 6b 1a 08
""")


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def grid(g, k):
    w, h, data, *_ = terrain(g.data, g.layouts[g.lids[k]])
    return [list(unpack_from(f"<{w}H", data, 2 * w * y)) for y in range(h)]


def diff(a, b):
    assert len(a) == len(b) and len(a[0]) == len(b[0])
    return [
        (x, y, v, b[y][x])
        for y, row in enumerate(a)
        for x, v in enumerate(row)
        if v != b[y][x]
    ]


def changes(g):
    for k in (TOWN, *FLOORS):
        old = grid(g, k)
        new = street(old) if k == TOWN else floor(1 + FLOORS.index(k))
        yield g.lids[k], g.names[k], diff(old, new)


def warp(x, y, dest, idx):
    return pack("<hhBBBB", x, y, 0, idx, dest[1], dest[0])


class Builder:
    def __init__(self, src):
        self.src = src
        self.rom = bytearray(src)
        self.game = Campaign(src)
        self.pos = START
        assert not any(src[START:LIMIT])
        assert pointer(src, 0x1516C90 + 96 * 4) == TABLE

    def write(self, p, b):
        self.rom[p : p + len(b)] = b

    def add(self, b):
        p = self.pos
        self.pos += (len(b) + 3) & ~3
        assert self.pos <= LIMIT
        self.write(p, b)
        return p

    def talk(self, text):
        s = EventScripts(self.pos)
        s.raw("6a 5a")
        s.message("line")
        s.raw("6c 02")
        s.text("line", text)
        return self.add(s.resolve())

    def actor(self, local, gfx, xy, code, hide=0):
        return pack(
            "<BHBhhBBBxHHIHxx",
            local,
            gfx,
            0,
            *xy,
            3,
            8,
            0,
            0,
            0,
            code + 0x8000000,
            hide,
        )

    def replace(self, p, old, new):
        assert self.src[p : p + len(old)] == old and len(new) == len(old), hex(p)
        self.write(p, new)

    def mart_corners(self):
        # Variantes em dois slots vazios. Só J489 os usa. Não alterar o Mart
        # de grama, o comportamento das peças nem a camada frontal da sombra.
        r = self.src
        layout = self.game.layouts[489]
        primary = pointer(r, layout + 16)
        secondary = pointer(r, layout + 20)
        assert (primary, secondary) == (0x10B81E0, 0x10B8180)
        blocks = pointer(r, primary + 12)
        attrs = pointer(r, primary + 16)
        sand = blocks + 16 * 0xD9
        for source, dest in MART_CORNERS:
            front = blocks + 16 * source + 8
            attr = attrs + 4 * source
            index = dest - 640
            self.replace(pointer(r, secondary + 12) + 16 * index, bytes(16),
                         r[sand:sand+8] + r[front:front+8])
            self.replace(pointer(r, secondary + 16) + 4 * index, bytes(4), r[attr:attr+4])

    def street_events(self):
        # Não deslocar nenhum dos sete índices (incluem porto, casa e loja).
        ev = 0x1541008
        assert pointer(self.src, self.game.headers[TOWN]+4) == ev
        warps = bytearray(self.src[0x1540FD0:0x1541008])
        assert unpack_from("<hh", warps, 32) == (19, 11)
        pack_into("<hh", warps, 32, *MART)
        warps += warp(*DOOR, FLOORS[0], 1)
        self.replace(ev+1, b"\x07", b"\x08")
        self.replace(ev+8, address(0x1540FD0), address(self.add(warps)))
        # Bill sai ao leste do telhado em vez de descer pela parede (21,8).
        for p, old, new in [
            (0x34250B, "0b 08 08 08 08 08 08 fe", "0b 0b 08 08 08 08 08 fe"),
            (0x3425FD, "0b 08 08 0b 12 54 fe", "0b 0b 08 08 12 54 fe"),
            (0x34261A, "08 0b 08 08 28 12 0b 12 54 fe", "08 0b 0b 08 28 12 08 12 54 fe"),
            (0x3423B9, "15", "16"),
        ]:
            self.replace(p, bytes.fromhex(old), bytes.fromhex(new))
        self.replace(0x12BC6DE, b"\x11", b"\0")
        self.replace(0x51FD14, address(0x154759D), address(self.add(RESUME) | 1))

    def family(self):
        # Porta 96.53, inclusive a substituição por 96.110 quando é a origem.
        self.replace(0x1331818, b"\x06", b"\x04")
        visitor = self.actor(1, 19, (7, 4), self.talk(
            "The house with two dormers\nis where Blaine lives."))
        self.replace(0x15441DC, b"\x02", b"\x01")
        self.replace(0x15441E0, address(0x15441AC), address(self.add(visitor)))
        self.replace(0x1540F90, address(0x1544200), address(0x3F3187))

    def occupants(self, i):
        if i == 3:
            # Os originais, inclusive FLAG_TEMP_1C e os dois scripts de conversa.
            pair = bytearray(self.src[0x15441AC:0x15441DC])
            pack_into("<hh", pair, 28, 11, 5)
            return pair
        gfx, pos, line = [
            (26, (5, 5), "Welcome to the old house.\nBlaine lives on floor four."),
            (39, (7, 3), "Blaine keeps a book of\nriddles on every shelf."),
            (19, (9, 6), "The soup simmers all day\non heat from the volcano."),
        ][i]
        return self.actor(1, gfx, pos, self.talk(line))

    def build(self):
        r = self.src
        self.mart_corners()
        self.street_events()
        self.family()
        # Completar a seção da família (Circuit e Cinnabar) e a dos quatro pisos.
        p = pointer(r, 0x89F928)
        sections = r[p:p+216] + half(125, 125, 96, 96, 96, 96, 96, 96)
        self.replace(0x89F928, address(p)+half(108), address(self.add(sections))+half(116))
        model = self.game.layouts[442]
        pair = bancos(r, model, self.add)
        for i, (key, lid) in enumerate(zip(FLOORS, LAYOUTS, strict=True)):
            assert lid not in self.game.layouts
            rows = floor(i+1)
            w, h = len(rows[0]), len(rows)
            # Incluir o último metatile do banco privado na exportação inicial.
            blank = half(0x3001)*(w*h-1) + half(0x685)
            layout = (pack("<II", w, h) + r[model+8:model+12]
                      + address(self.add(blank)) + pair + r[model+24:model+28])
            addr = address(self.add(layout))
            self.write(pointer(r, 0x9B5EC)+4*(lid-1), addr)
            doors = (b"".join(warp(x, 9, TOWN, 7) for x in (6, 7, 8)) if not i
                     else warp(2, 2, FLOORS[i-1], 3 if i == 1 else 1))
            if i < 3:
                doors += warp(12, 2, FLOORS[i+1], 0)
            people = self.occupants(i)
            events = (bytes([len(people)//24, len(doors)//8, 0, 0])
                      + address(self.add(people)) + address(self.add(doors)) + bytes(8))
            head = bytearray(r[0x1540F88:0x1540FA4])
            head[:8] = addr + address(self.add(events))
            if i < 3:
                head[8:12] = address(0x3F3187)
            head[18:20] = half(lid)
            head[24] = i+1
            self.replace(TABLE+4*key[1], bytes(4), address(self.add(head)))
        print("Fim da reserva", hex(self.pos), flush=True)
        return bytes(self.rom)


def build(base, out):
    import migrar
    from aplicar_edicoes import patch

    orig = migrar.pair(base)
    ref = json.loads((HERE.parent / "gen1-4-mordida/manifest.json").read_text())
    for ed, d in orig.items():
        if sha256(d).hexdigest() != ref[ed]["rom_sha256"]:
            raise ValueError("Usar o par do PR #400")
    initial = {ed: Builder(d).build() for ed, d in orig.items()}
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        folder = root / "projeto"
        migrar.export(folder, initial)
        paths = set()
        for lid, name, rows in changes(Campaign(initial["Normal"])):
            common["edit"](folder, lid, name, rows)
            paths.add(f"data/layouts/J{lid}/map.bin")
        final = {ed: patch(d, folder, paths) for ed, d in initial.items()}
        rebuilt = root / "final"
        migrar.export(rebuilt, final)
        if migrar.differences(rebuilt, folder):
            raise ValueError("A edição do Porymap difere da ROM")
        migrar.export(root / "base", orig)
        before, after = migrar.files(root / "base"), migrar.files(rebuilt)
        assert before.keys() <= after.keys()
        paths = {
            k
            for k in after
            if k not in before or before[k].read_bytes() != after[k].read_bytes()
        }
        migrar.save_pair(out, orig, final, paths, rebuilt)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
