"""Acrescenta os eventos, submete as fachadas ao Porymap e compara a releitura."""

import json
import shutil
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from struct import pack, unpack_from
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / "tools/hoenn"), str(ROOT / "tools/porymap")]
from build_gen1_4_good_rod import RESULT, EventScripts, address, half
from build_gen1_4_third_rival import GCC_FLAGS
from campanha import Campaign, pointer, terrain
from moradores import FAMILY, GYMS, LEADERS, OPPONENTS, SEATS, STREET, UPPER, WON
from portas_residenciais import PORTAS, draw

common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
TABLE = 0x153F000
CODE = TABLE + 0x200
START = CODE + 0x400
LIMIT = 0x154C000
HIDE = 0x1C


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def catalog():
    n = 14
    for lid, doors in PORTAS.items():
        for i, (x, y, floors) in enumerate(doors):
            for floor in range(floors):
                name = f"JourneyJ{lid}Casa{i + 1:02}Piso{floor + 1}"
                yield n, lid, x, y, floor, name
                n += 1


def compile_code():
    with TemporaryDirectory() as temp:
        elf = Path(temp) / "revanche.elf"
        linker = Path(shutil.which("arm-none-eabi-ld")).parent
        subprocess.run(
            [
                "arm-none-eabi-gcc",
                f"-B{linker}/",
                *GCC_FLAGS,
                "-Os",
                "-Wl,--build-id=none",
                "-Wl,-e,Rematch",
                f"-Wl,-Ttext={CODE + 0x8000000:#x}",
                str(HERE / "revanche.c"),
                "-o",
                elf,
            ],
            check=True,
        )
        out = elf.with_suffix(".bin")
        subprocess.run(
            [
                "arm-none-eabi-objcopy",
                "-O",
                "binary",
                "-j",
                ".text",
                "-j",
                ".rodata",
                elf,
                out,
            ],
            check=True,
        )
        symbols = {
            n: int(a, 16)
            for a, t, n in (
                line.split()
                for line in subprocess.check_output(
                    ["arm-none-eabi-nm", elf], text=True
                ).splitlines()
            )
            if t == "T"
        }
        adapter = elf.with_suffix(".o")
        raw = elf.with_suffix(".raw")
        param = f"restore={symbols['Restore'] | 1}"
        subprocess.run(
            ["arm-none-eabi-as", "--defsym", param, HERE / "retomar.s", "-o", adapter],
            check=True,
        )
        subprocess.run(
            ["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", adapter, raw],
            check=True,
        )
        return out.read_bytes(), symbols["Rematch"] - 0x8000000, raw.read_bytes()


def restore_table(game):
    data = bytearray()
    for lid, name, rows in changes(game):
        k = next(k for k, v in game.names.items() if v == name)
        data += pack("<BBH", *k, len(rows))
        for x, y, a, b in rows:
            dest = (255, 255)
            if not a & 0xC00 and b & 0xC00:
                if lid == 3:
                    dest = (38, 15)
                elif lid == 487:
                    dest = (8, 36) if x < 13 else (14, 37)
                elif lid == 489:
                    dest = (14, 5)
                elif lid == 609:
                    dest = (x, 40)
                elif lid == 8:
                    dest = (43, 42) if x < 45 else (47, 45)
                else:
                    raise ValueError((lid, x, y))
            data += pack("<BBHHBB", x, y, a, b, *dest)
    return data + half(0xFFFF)


class Builder:
    def __init__(self, src, compiled):
        self.src = src
        self.rom = bytearray(src)
        self.game = Campaign(src)
        self.head = dict(self.game.headers)
        self.towns = {l: k for k, l in self.game.lids.items() if k[0] in (0, 37)}
        self.rooms = {}
        self.info = []
        self.pos = START
        if any(src[TABLE:LIMIT]) or pointer(src, 0x1516C90 + 96 * 4) != 0x51E080:
            raise ValueError("Área ocupada ou grupo de mapas incompatível")
        code, self.entry, stub = compiled
        self.continue_at = 0x1546000
        table = restore_table(self.game)
        assert self.continue_at + len(table) <= LIMIT
        self.write(self.continue_at, table)
        hook = 0x51FCE0
        assert len(stub) <= 48 and not any(src[hook : hook + len(stub)])
        assert src[0x151292:0x151296] == common["call"](0x4EF900)
        self.write(hook, stub)
        self.write(0x151292, common["call"](hook))
        assert len(code) <= START - CODE
        self.write(CODE, code)
        self.empty = self.add(bytes(1))
        self.upper = iter(UPPER)

    def write(self, p, b):
        self.rom[p : p + len(b)] = b

    def add(self, b):
        p = self.pos
        self.pos += (len(b) + 3) & ~3
        assert self.pos <= self.continue_at
        self.write(p, b)
        return p

    def events(self, k, objects=b"", warps=b"", fresh=False):
        p = self.head[k] + 4
        old = (
            bytes(20)
            if fresh
            else self.rom[pointer(self.rom, p) : pointer(self.rom, p) + 20]
        )
        header = bytearray(old)
        for index, size, records in ((0, 24, objects), (1, 8, warps)):
            if not records:
                continue
            prev = b""
            i = 4 + 4 * index
            if old[index]:
                start = pointer(self.rom, pointer(self.rom, p) + i)
                prev = self.rom[start : start + size * old[index]]
            assert len(records) % size == 0
            header[index] += len(records) // size
            header[i : i + 4] = address(self.add(prev + records))
        self.write(p, address(self.add(header)))

    def talk(self, text):
        s = EventScripts(self.pos)
        s.raw("6a 5a")
        s.message("line")
        s.raw("6c 02")
        s.text("line", text)
        return self.add(s.resolve())

    def duel(self, i, name):
        s = EventScripts(self.pos)
        s.raw("6a 5a")
        s.raw(b"\x2b" + half(WON[i]))
        s.jump("06 00", "bye")
        s.jump("0f 00", "question")
        s.raw("09 05 68")
        s.eq(RESULT, 0, "bye")
        s.raw(b"\x16" + half(0x8004, OPPONENTS[i]))
        s.jump("23", self.entry | 1)
        s.eq(RESULT, 0, "weak")
        s.raw("27")
        s.eq(RESULT, 0, "bye")
        s.message("again")
        s.jump("05", "bye")
        s.label("weak")
        s.message("need")
        s.label("bye")
        s.raw("6c 02")
        s.text("question", f"{name} here!\nReady for a rematch?")
        s.text("again", "That was a good match!\nCome back any time.")
        s.text(
            "need",
            "Bring two partners who\ncan fight together."
            if i == 6
            else "Let your team rest first.\nI will wait here.",
        )
        return self.add(s.resolve())

    def visibility(self, k, flag, old_hide=None):
        # A condição substitui só o filtro local do ator. Encadear o ON_LOAD
        # anterior e conservar os demais gatilhos e as flags dos eventos.
        p = self.head[k] + 8
        off = pointer(self.rom, p)
        rest = bytearray()
        before = None
        while self.rom[off]:
            if self.rom[off] == 1:
                before = pointer(self.rom, off + 1)
            else:
                rest += self.rom[off : off + 5]
            off += 5
        s = EventScripts(self.pos)
        s.raw(b"\x2a" + half(HIDE))
        s.raw(b"\x2b" + half(flag))
        if old_hide is None:
            s.jump("06 01", "go")
        else:
            s.jump("06 01", "hide")
            s.raw(b"\x2b" + half(old_hide))
            s.jump("06 00", "go")
        s.label("hide")
        s.raw(b"\x29" + half(HIDE))
        s.label("go")
        if before:
            s.jump("05", before)
        else:
            s.raw("02")
        self.write(
            p,
            address(self.add(b"\x01" + address(self.add(s.resolve())) + rest + b"\0")),
        )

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

    def homes(self):
        family = {(l, x, y) for l, x, y, _, _ in FAMILY}
        n = 14
        section_list = bytearray()
        for lid, doors in PORTAS.items():
            town = self.towns[lid]
            base = self.head[town]
            section = self.src[base + 20]
            wid = len(self.game.map(town)["warp_events"])
            added = b""
            for j, (x, y, total) in enumerate(doors):
                # O primeiro evento de saída de Hoenn fica no capacho.
                # Nas plantas de três saídas, selecionar a central. Six Island tem uma só.
                if lid == 8:
                    plan = [(15, 12)]
                elif total == 1:
                    plan = [
                        [(9, 10), (3, 0), (11, 10)][j % 3]
                        if lid < 480
                        else [(43, 0), (40, 4), (44, 18), (69, 3)][j % 4]
                    ]
                elif total == 2:
                    plan = [(48, 0), (48, 1)] if j % 2 == 0 else [(11, 8), (11, 9)]
                else:
                    plan = [(11, 13)] + [(11, 14)] * (total - 2) + [(11, 15)]
                self.rooms[lid, x, y] = (96, n)
                added += pack(
                    "<hhBBBB",
                    x,
                    y,
                    0,
                    int(
                        len(self.game.map(plan[0])["warp_events"]) - int(total > 1) == 3
                    ),
                    n,
                    96,
                )
                for f, src in enumerate(plan):
                    k = 96, n
                    h = self.head[src]
                    model = self.src[h : h + 28]
                    self.head[k] = self.add(
                        model[:8]
                        + address(self.empty)
                        + bytes(4)
                        + self.src[base + 16 : base + 18]
                        + model[18:20]
                        + bytes([section])
                        + model[21:24]
                        + bytes([f + 1])
                        + model[25:]
                    )
                    section_list += half(section)
                    m = self.game.map(src)
                    warps = b""
                    for a, w in enumerate(m["warp_events"]):
                        if f == 0 and a < len(m["warp_events"]) - int(total > 1):
                            dest = wid + j, town[1], town[0]
                        elif f > 0 and a == 0:
                            prev = self.game.map(plan[f - 1])["warp_events"]
                            dest = len(prev) - 1, n - 1, 96
                        else:
                            dest = 0, n + 1, 96
                        warps += pack("<hhBBBB", w["x"], w["y"], w["elevation"], *dest)
                    obj = b""
                    if f or (lid, x, y) not in family:
                        line = next(self.upper) if f else STREET[lid][j]
                        seats = {
                            297: [(2, 4), (5, 4)],
                            294: [(2, 4), (3, 5)],
                            295: [(2, 5), (3, 4)],
                            296: [(2, 4), (1, 5)],
                            313: [(5, 4), (8, 4)],
                            314: [(6, 4), (4, 5)],
                            628: [(4, 4), (8, 4)],
                            629: [(5, 4), (7, 5)],
                        }
                        seat = seats.get(self.game.lids[src], [(3, 4), (7, 4), (2, 5)])[
                            j % 2
                        ]
                        gfx = (
                            17,
                            18,
                            19,
                            20,
                            24,
                            25,
                            26,
                            29,
                            31,
                            33,
                            38,
                            39,
                            44,
                            46,
                            50,
                            55,
                        )[(j + f + lid) % 16]
                        obj = self.actor(1, gfx, seat, self.talk(line))
                    self.events(k, obj, warps, True)
                    n += 1
            self.events(town, warps=added)
        table = self.src[0x51E080 : 0x51E080 + 56] + b"".join(
            address(self.head[96, i]) for i in range(14, n)
        )
        assert n == 95 and len(table) <= CODE - TABLE and next(self.upper, None) is None
        self.write(TABLE, table)
        self.write(0x1516C90 + 96 * 4, address(TABLE))
        old = pointer(self.src, 0x89F928)
        # A tabela de seções da base termina em 96.12. Incluir primeiro
        # a região do Mart de Pallet (96.13), antes dos novos interiores.
        assert unpack_from("<I", self.src, 0x89F92C)[0] == 13
        shop = half(self.src[self.head[96, 13] + 20])
        self.write(
            0x89F928,
            address(self.add(self.src[old : old + 26] + shop + section_list)) + pack("<I", n),
        )

    def leaders(self):
        for i, (lid, x, y, name, text) in enumerate(FAMILY):
            town = self.towns[lid]
            home = self.rooms.get((lid, x, y))
            if home is None:
                w = next(
                    w
                    for w in self.game.map(town)["warp_events"]
                    if (w["x"], w["y"]) == (x, y)
                )
                home = next(k for k, v in self.game.ids.items() if v == w["dest_map"])
            p = pointer(self.rom, self.head[home] + 4)
            last = self.rom[p]
            gym = GYMS[i]
            self.game.map(gym)
            duel = self.duel(i, name)
            extra = b""
            ids = [LEADERS[i], 9] if i == 6 else [LEADERS[i]]
            for j, local in enumerate(ids):
                entry = next(
                    e
                    for e in self.game.offsets[gym, "object_events"]
                    if self.src[e] == local
                )
                gfx = unpack_from("<H", self.src, entry + 1)[0]
                original = unpack_from("<H", self.src, entry + 20)[0]
                if original:
                    self.visibility(gym, WON[i], original)
                self.write(entry + 20, half(HIDE if original else WON[i]))
                extra += self.actor(last + j + 1, gfx, SEATS[i][j], duel, HIDE)
            extra += self.actor(
                last + len(ids) + 1,
                (19, 26, 31, 39, 25, 46)[i % 6],
                SEATS[i][-1],
                self.talk(text),
            )
            self.events(home, extra)
            self.visibility(home, WON[i])
            self.info.append(
                {
                    "name": name,
                    "town": town,
                    "door": (x, y),
                    "home": home,
                    "leader": last + 1,
                    "gym": gym,
                    "won": WON[i],
                    "opponent": OPPONENTS[i],
                }
            )

    def build(self):
        self.homes()
        self.leaders()
        print("Fim da reserva", hex(self.pos))
        return bytes(self.rom)


def changes(g):
    for lid in PORTAS:
        k = next(k for k, v in g.lids.items() if v == lid and k[0] in (0, 37))
        m = g.map(k)
        taken = {
            (e["x"], e["y"])
            for kind in ("warp_events", "object_events", "coord_events", "bg_events")
            for e in m[kind]
        }
        w, h, data, *_ = terrain(g.data, g.layouts[lid])
        grid = [list(unpack_from(f"<{w}H", data, 2 * w * y)) for y in range(h)]
        yield lid, g.names[k], draw(lid, grid, taken)


def build(base, out):
    import migrar
    from aplicar_edicoes import patch

    orig = migrar.pair(base)
    ref = json.loads((HERE.parent / "gen1-4-water-path-original/manifest.json").read_text())
    for ed, d in orig.items():
        if sha256(d).hexdigest() != ref[ed]["rom_sha256"]:
            raise ValueError("Usar o par do PR #327")
    compiled = compile_code()
    initial = {}
    for ed, d in orig.items():
        b = Builder(d, compiled)
        initial[ed] = b.build()
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        folder = root / "projeto"
        migrar.export(folder, initial)
        paths = set()
        for lid, name, rows in changes(Campaign(orig["Normal"])):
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
        (out / "montagem/enderecos.json").write_text(
            json.dumps(b.info, indent=2) + "\n"
        )


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
