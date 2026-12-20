"""Cruzar cada nova passagem de Surf nos dois sentidos com comandos no mGBA."""

from hashlib import sha256
import json, sys
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "sem-bases"))
from prova import Run, bridge, game, FIELD, fast
from divisas_248 import Trip

layer = run_path(str(HERE.parents[2] / "mods/hoenn/gen1-4-saidas-surf/montar.py"))
from campanha import Campaign, terrain


def visit(c, ed, dest, only):
    dest.mkdir(parents=True, exist_ok=True)
    cart, seed = game(ed)
    data = cart.read_bytes()
    rom = Campaign(data)

    def end(k, side, u):
        w, h = terrain(data, rom.layouts[rom.lids[k]])[:2]
        return {"up": (u, 0), "down": (u, h - 1), "left": (0, u), "right": (w - 1, u)}[
            side
        ]

    with TemporaryDirectory() as tmp:
        g = Run(c, cart, seed, Path(tmp), FIELD)
        t = Trip(g, dest)
        log = {}
        camera_log = {}

        def camera(key, side, first, width):
            # Ler da RAM tanto a margem local quanto a que o jogo copiou
            # do vizinho. Uma conexão no JSON sozinha não garante passagem.
            stride = c.read32(0x03002610)
            base = c.read32(0x03002618)
            assert stride == len(layer["grid"](rom, key)[0]) + 15
            assert g.location() == key
            dx, dy = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}[
                side
            ]
            bank = rom.banks[rom.lids[key], 0]
            sea = 0x1170 if bank == "gTileset_P10B9050" else 0x112B
            for u in range(first, first + width):
                x, y = end(key, side, u)
                for i, j in [(x, y), (x + dx, y + dy)]:
                    val = c.read16(base + 2 * ((j + 7) * stride + i + 7)) & 0xFFFF
                    assert val == sea, (key, i, j, hex(val), hex(sea))
            camera_log.setdefault(tag, []).append([*key, first, width, sea])

        def start(k, x, y):
            try:
                g.warp(k, x, y)
            except AssertionError:
                print(
                    "init",
                    t.state(),
                    g.unlocked(),
                    hex(c.read32(0x30067D8)),
                    flush=True,
                )
                t.shot("failed")
                raise
            t.repel(400)
            c.frames(200, 0)

        try:
            fast(c)
            # Evitar a cena de chegada à ilha na sessão descartável.
            c.write16(c.read32(0x030052CC) + 0x2198 + 2 * 0x186, 1)
            for tag, k, d, j, i, v, width in layer["PASSAGES"]:
                if only and tag not in only:
                    continue
                step = (width - 1) // 2
                inv = layer["INVERSE"][d]
                x, y = end(k, d, i + step)
                tx, ty = end(j, inv, v + step)
                print(ed, tag, k, x, y, "->", j, tx, ty, flush=True)
                if tag == "two":
                    start(k, 12, 19)
                    t.shot("two-porto")
                    for key in "LLDDDD":
                        t.move(key)
                    assert t.state() == (0x250D, x, y, 8)
                elif tag != "four":
                    start(k, x, y)
                else:
                    # Chegar ao canal a partir do lado esquerdo do barco da foto.
                    start(k, 2, 38)
                    for key in "UUU" + "R" * 9 + "DDDD":
                        t.move(key)
                    assert t.state() == (0x250F, x, y, 8)
                camera(k, d, i, width)
                t.shot(tag + "-ida")
                p = len(t.track)
                t.move(d[0].upper(), border=(256 * j[0] + j[1], tx, ty))
                c.frames(215, 0)
                if tag == "four":
                    for _ in range(6):
                        t.move("D")
                    t.move("D", border=(0x5C1D, tx, 0))
                    for _ in range(3):
                        t.move("D")
                    t.shot("canal")
                    for _ in range(3):
                        t.move("U")
                    t.move("U", border=(0x5C18, tx, 6))
                    for _ in range(6):
                        t.move("U")
                if tag == "two":
                    t.move("D")
                    for _ in range(13):
                        t.move("R")
                    t.shot("two-encosta")
                    t.move("R", border=(0x5F24, 0, 1))
                    t.shot("two-leste")
                    t.move("L", border=(0x5A19, 23, 1))
                    for _ in range(13):
                        t.move("L")
                    t.move("U")
                camera(j, inv, v, width)
                t.shot(tag + "-volta")
                t.move(inv[0].upper(), border=(256 * k[0] + k[1], x, y))
                camera(k, d, i, width)
                log[tag] = t.track[p:]
                assert all(s[-1] == 8 for s in log[tag]), log[tag]
            if not only or "four" in only:
                start((37, 15), 0, 32)
                p = len(t.track)
                t.move("L", border=(0x5C14, 7, 3))
                t.move("R", border=(0x250F, 0, 32))
                log["oeste"] = t.track[p:]
                for x, tag in [(2, "barco"), (33, "gelo")]:
                    start((37, 15), x, 38)
                    before = t.state()
                    g.press(128, 28, 35)
                    assert t.state() == before
                    t.shot(tag)
            (dest / "visita.json").write_text(
                json.dumps(
                    dict(
                        rom=sha256(data).hexdigest(),
                        passagens=log,
                        cameras=camera_log,
                        telas=t.frames,
                    ),
                    indent=2,
                )
                + "\n"
            )
        finally:
            c.stop()


if __name__ == "__main__":
    for ed in ("Normal", "Hard") if sys.argv[3] == "ambas" else [sys.argv[3]]:
        visit(bridge(Path(sys.argv[1])), ed, Path(sys.argv[2]) / ed, sys.argv[4:])
