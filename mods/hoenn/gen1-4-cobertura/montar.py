"""Instala os eventos de Ever Grande, submete as plantas ao Porymap e compara a releitura."""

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
from plantas_ever_grande import FLOORS, LAYOUT, MODELS, OLD, SHOP, TOWN, fachada, planta

common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
TABLE = 0x153F000
CODE = 0x1547500
START = 0x1547800
LIMIT = 0x1549000  # início da reserva do cais de Cerulean


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def compile_code():
    with TemporaryDirectory() as temp:
        elf = Path(temp) / "presente.elf"
        linker = Path(shutil.which("arm-none-eabi-ld")).parent
        subprocess.run(
            [
                "arm-none-eabi-gcc",
                f"-B{linker}/",
                *GCC_FLAGS,
                "-Os",
                "-Wl,--build-id=none",
                "-Wl,-e,Beldum",
                f"-Wl,-Ttext={CODE + 0x8000000:#x}",
                str(HERE / "presente.c"),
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
        param = f"restore={symbols['Retomar'] | 1}"
        subprocess.run(
            ["arm-none-eabi-as", "--defsym", param, HERE / "retomar.s", "-o", adapter],
            check=True,
        )
        subprocess.run(
            ["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", adapter, raw],
            check=True,
        )
        return out.read_bytes(), symbols["Beldum"] - 0x8000000, raw.read_bytes()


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
        new = fachada(grid(g, k)) if k == TOWN else planta(1 + FLOORS.index(k))
        yield g.lids[k], g.names[k], diff(old, new)


def warp(x, y, dest, idx):
    return pack("<hhBBBB", x, y, 0, idx, dest[1], dest[0])


class Builder:
    def __init__(self, src, compiled):
        self.src = src
        self.rom = bytearray(src)
        self.game = Campaign(src)
        self.head = dict(self.game.headers)
        self.pos = START
        assert pointer(src, 0x1516C90 + 96 * 4) == TABLE and self.game.lids[SHOP] == 63
        assert not any(src[TABLE + 384 : TABLE + 392]) and not any(src[0x15473EE:LIMIT])
        code, self.entry, stub = compiled
        assert CODE + len(code) <= START
        self.write(CODE, code)
        hook = 0x51FD10
        assert len(stub) <= 48 and not any(src[hook : hook + len(stub)])
        self.write(hook, stub)
        site = 0x1A80BE
        self.replace(site, bytes.fromhex("e0 f7 cd fc"), common["call"](hook, site))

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

    def events(self, k, actors, warps):
        assert len(actors) % 24 == len(warps) % 8 == 0
        data = (
            bytes([len(actors) // 24, len(warps) // 8, 0, 0])
            + address(self.add(actors))
            + address(self.add(warps))
            + bytes(8)
        )
        self.write(self.head[k] + 4, address(self.add(data)))

    def structure(self):
        r = self.src
        for k in FLOORS[2:]:
            h = self.head[FLOORS[0]]
            self.head[k] = self.add(r[h : h + 28])
            self.write(TABLE + 4 * k[1], address(self.head[k]))
        # Registrar também a seção da loja do #332, preservando seu cabeçalho.
        p = pointer(r, 0x89F928)
        self.replace(
            0x89F928,
            address(p) + half(95),
            address(self.add(r[p : p + 190] + half(15, 15, 15))) + half(98),
        )
        # Reaproveitar quatro índices sem mapas ativos. Os layouts
        # compartilhados J59 e J60 e a tabela de ponteiros permanecem no lugar.
        for i, (k, template) in enumerate(zip(FLOORS, MODELS, strict=True)):
            a = planta(i + 1)
            w, h = len(a[0]), len(a)
            p = pointer(r, self.head[template])
            new = (
                pack("<II", w, h)
                + r[p + 8 : p + 12]
                + address(self.add(half(0x332C) * (w * h)))
                + r[p + 16 : p + 28]
            )
            layout = address(self.add(new))
            assert LAYOUT + i not in self.game.layouts
            self.write(pointer(r, 0x9B5EC) + 4 * (LAYOUT + i - 1), layout)
            self.write(self.head[k], layout)
            self.write(self.head[k] + 18, half(LAYOUT + i))
            self.write(self.head[k] + 24, bytes([i + 1]))
            self.write(self.head[k] + 8, address(0x3F3187))
        bank = pointer(r, self.game.layouts[9] + 20)
        tiles = pointer(r, bank + 12)
        attr = pointer(r, bank + 16)
        for i, source in enumerate((0xB0, 0xB3, 0xB6, 0xBA, 0xB2, 0xB5)):
            dst = 0xD0 + i
            art = tiles + source * 16
            self.replace(
                tiles + dst * 16,
                bytes(16),
                half(0x3062, 0x3063, 0x3072, 0x3073) + r[art + 8 : art + 16],
            )
            self.write(attr + dst * 2, r[attr + source * 2 : attr + source * 2 + 2])

    def resume(self):
        # Prolongar a tabela de fachadas da camada moradias.
        rows = diff(grid(self.game, TOWN), fachada(grid(self.game, TOWN)))
        data = pack("<BBH", *TOWN, len(rows))
        for x, y, a, b in rows:
            dest = (14, 49) if not a & 0xC00 and b & 0xC00 else (255, 255)
            data += pack("<BBHHBB", x, y, a, b, *dest)
        assert (
            self.src[0x15473EC:0x15473EE] == half(65535)
            and 0x15473EE + len(data) <= CODE
        )
        self.write(0x15473EC, data + half(65535))

    def move(self):
        # Concluir a missão do Centro Espacial, inclusive em partidas
        # com a visita pendente. Não voltar a entregar Dive.
        finish = self.add(bytes.fromhex("29 2e 01 29 14 03 29 ad 03 16 c6 40 02 00 03"))
        self.replace(
            0x2DE19C, bytes.fromhex("16 c6 40 01 00"), b"\x04" + address(finish)
        )
        pending = self.add(
            bytes.fromhex("21 c6 40 01 00 07 01") + address(finish) + b"\x02"
        )
        on_warp = b"\x03" + address(pending) + b"\x00"
        self.write(self.head[OLD] + 8, address(self.add(on_warp)))
        for p, old, line in [
            (
                0x2DE184,
                0x2DEAB4,
                "Come see us in Ever Grande!\nWe live on the fourth floor.",
            ),
            (0x29BF6A, 0x29C0B3, "Steven and his family now\nlive in Ever Grande."),
        ]:
            s = EventScripts(self.pos)
            s.text("line", line)
            self.replace(p, address(old), address(self.add(s.resolve())))
        self.events(
            OLD,
            self.actor(
                1,
                20,
                (7, 5),
                self.talk("Steven moved to floor four\nby the Ever Grande Gym."),
            ),
            warp(3, 7, (0, 6), 6) + warp(4, 7, (0, 6), 6),
        )
        # Manter apelido, equipe, PC, falta de espaço e flags da entrega original.
        give = self.add(
            b"\x16"
            + half(0x4001, 374)
            + b"\x23"
            + address(self.entry | 1)
            + b"\x05"
            + address(0x2DC7F8)
        )
        self.replace(0x2DC7D1, address(0x2DC7E0), address(give))
        prompt = self.src[0x2DCB1D:0x2DCB6C].split(b"\xfb")
        assert len(prompt) == 3
        message = EventScripts(self.pos)
        message.text("beldum", "A shiny Beldum!\nIts nature is Adamant.")
        prompt[1] = message.resolve()[:-1]
        self.replace(
            0x2DC7BF, address(0x2DCB1D), address(self.add(b"\xfb".join(prompt)))
        )
        # Revanche após a vitória local. Bola após a Liga e antes do resgate.
        s = EventScripts(self.pos)
        s.raw("2a 1c 00 2b 42 10")
        s.jump("06 01", "ball")
        s.raw("29 1c 00")
        s.label("ball")
        s.raw("2b 5a 0b")
        s.jump("06 00", "hide")
        s.raw("2b 2a 01")
        s.jump("06 01", "hide")
        s.raw("2a c8 03 02")
        s.label("hide")
        s.raw("29 c8 03 02")
        load = self.add(s.resolve())
        self.write(
            self.head[FLOORS[3]] + 8,
            address(self.add(b"\x01" + address(load) + on_warp)),
        )

    def apartments(self):
        first, second, third, top = FLOORS
        self.events(
            first,
            self.actor(1, 20, (6, 4), 0x3F3083) + self.actor(2, 8, (2, 6), 0x3F30BA),
            warp(3, 8, TOWN, 4) + warp(4, 8, TOWN, 4) + warp(3, 1, second, 0),
        )
        self.events(
            second,
            self.actor(1, 29, (7, 4), 0x3F3188) + self.actor(2, 19, (2, 4), 0x3F31BF),
            warp(3, 1, first, 2) + warp(1, 1, third, 0),
        )
        self.events(
            third,
            self.actor(
                1,
                29,
                (11, 4),
                self.talk("Steven blasts heavy metal\nupstairs every night!"),
            )
            + self.actor(
                2,
                8,
                (3, 5),
                self.talk("Our plates rattle whenever\nhe turns up the bass!"),
            ),
            warp(3, 1, second, 1) + warp(1, 1, top, 0),
        )
        self.events(
            top,
            self.actor(1, 438, (10, 5), 0x15446F4, 0x1C)
            + self.actor(2, 59, (12, 5), 0x2DC7BC, 968)
            + self.actor(3, 342, (7, 9), 0x2DC888)
            + self.actor(
                4,
                19,
                (8, 6),
                self.talk("We moved from Mossdeep.\nMy son still loves stones."),
            )
            + self.actor(5, 199, (16, 9), 0x2DC888),
            warp(1, 1, third, 1),
        )

    def build(self):
        self.structure()
        self.resume()
        self.move()
        self.apartments()
        print("Fim da reserva", hex(self.pos), flush=True)
        return bytes(self.rom)


def build(base, out):
    import migrar
    from aplicar_edicoes import patch

    orig = migrar.pair(base)
    ref = json.loads((HERE.parent / "gen1-4-ever-grande/manifest.json").read_text())
    for ed, d in orig.items():
        if sha256(d).hexdigest() != ref[ed]["rom_sha256"]:
            raise ValueError("Usar o par do PR #332")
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
