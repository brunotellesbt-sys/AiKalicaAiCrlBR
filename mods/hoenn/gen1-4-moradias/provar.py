"""Ensaios isolados de portas, escadas, conversas, ginásios e revanche em mGBA."""

import ctypes
import json
import sys
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [
    str(ROOT / "tools/porymap"),
    str(ROOT / "tools/hoenn"),
    str(ROOT / "Aqui/provas-gen1-4/ia4"),
    str(HERE.parent / "gen1-4-fire-emerald"),
]
from batalha import finish_battle
from campanha import Campaign
from moradores import LEADERS

FireRun = run_path(str(HERE.parent / "gen1-4-fire-emerald/provar.py"))["FireRun"]


def prove(lib, roms, output, ed, mode):
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder = output / ed / mode
    folder.mkdir(exist_ok=True, parents=True)
    seed = ROOT / "Aqui/provas-gen1-4/ia3/recifes-vermilion" / ed / "areia-antes.sav"
    rom = roms / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    homes = json.loads((HERE / "enderecos.json").read_text())
    g = FireRun(c, rom.resolve(), seed, folder, 0x081A7A31)
    g.initial_party = bytes(c.read8(0x020365CC + x) for x in range(600))
    q = Campaign(rom.read_bytes())
    rev = {v: k for k, v in q.ids.items()}
    report = {
        "rom": sha256(q.data).hexdigest(),
        "seed": sha256(seed.read_bytes()).hexdigest(),
        "cases": [],
    }

    def flag(n, on):
        a = c.read32(0x030052CC) + 0x1E30 + n // 8
        mask = 1 << (n % 8)
        c.write8(a, (c.read8(a) & ~mask) | (mask * on))

    def photo(name):
        Image.frombytes(
            "RGBA", (240, 160), ctypes.string_at(c.image(), 240 * 160 * 4)
        ).convert("RGB").save(folder / (name + ".png"))

    def record(*values):
        row = [*values, g.location(), g.position(), sorted(g.visible())]
        report["cases"].append(row)
        print(ed, mode, row, flush=True)

    def goto(k, loc):
        if g.location() == k and g.position() == loc:
            return
        g.warp(k, *loc)

    def check(k, loc=None):
        assert (
            g.location() == k and (loc is None or g.position() == loc) and g.unlocked()
        ), (k, loc, g.location(), g.position(), g.unlocked())

    def conversation(t, local, name, question=False):
        o = next(o for o in q.map(t)["object_events"] if o["journey_local_id"] == local)
        goto(t, (o["x"], o["y"] + 1))
        assert local in g.visible(), (name, local, g.visible())
        g.press(64, 2, 16)
        g.press(1, 2, 135)
        photo(name)
        assert not g.unlocked(), (t, local, name)
        if question:
            return
        for _ in range(6):
            g.press(1, 2, 55)
            if g.unlocked():
                break
        check(t)

    def doors():
        # Pular apenas as cenas de apresentação de Slateport e do PokéNav
        # em Rustboro, já cobertas pela campanha. A grade é a da ROM final.
        for var, val in [(0x405A, 7), (0x40D2, 2)]:
            c.write16(c.read32(0x30052CC) + 0x2198 + 2 * (var - 0x4000), val)
        for k in q.lids:
            if k[0] not in (0, 37):
                continue
            for w in q.map(k)["warp_events"]:
                z = rev[w["dest_map"]]
                if z[0] != 96 or z[1] < 14:
                    continue
                x, y = w["x"], w["y"]
                goto(k, (x, y + 1))
                photo(f"rua-{z[1]}")
                g.press(64, 14, 170)
                check(z)
                record("in", k, x, y)
                photo(f"dentro-{z[1]}")
                g.press(128, 14, 170)
                check(k, (x, y + 1))
                record("out", z)
        assert len(report["cases"]) == 94

    def upstairs():
        for n in range(14, 95):
            k = (96, n)
            for w in q.map(k)["warp_events"]:
                z = rev[w["dest_map"]]
                if z[0] != 96:
                    continue
                x, y = w["x"], w["y"]
                goto(k, (x, y + 1))
                g.press(64, 14, 150)
                if q.lids[k] in (628, 629):
                    g.press(16 if q.lids[k] == 628 else 32, 14, 155)
                check(z)
                record("escada", k, x, y)
                photo(f"escada-{n}-{z[1]}")
        assert len(report["cases"]) == 68

    def residents():
        for n in range(14, 95):
            k = (96, n)
            if any(tuple(h["home"]) == k for h in homes):
                continue
            conversation(k, 1, f"morador-{n}")
            record("morador", n)
        for h in homes:
            t = tuple(h["home"])
            family = h["leader"] + 1 + int(h["opponent"] == 271)
            flag(h["won"], False)
            conversation(t, family, "familia-" + h["name"])
            record("família", h["name"])
        assert len(report["cases"]) == 100

    def leaders():
        for i, h in enumerate(homes):
            k = tuple(h["gym"])
            t = tuple(h["home"])
            for n in (772, 913, 6194):
                flag(n, False)
            # O desafio de Norman em Petalburg fica na sala superior na fase 8.
            if i == 4:
                c.write16(c.read32(0x30052CC) + 0x2198 + 0x85 * 2, 8)
            for won in (False, True):
                flag(h["won"], won)
                for place, local, expected in [
                    (k, LEADERS[i], not won),
                    (t, h["leader"], won),
                ]:
                    o = next(
                        o
                        for o in q.map(place)["object_events"]
                        if o["journey_local_id"] == local
                    )
                    goto(place, (o["x"], o["y"] + 1))
                    photo(f"{i:02}-{place[0]}-{place[1]}-{int(won)}")
                    record(h["name"], won, place, local)
                    assert (local in g.visible()) == expected, (place, local, expected)
                    if i == 6:
                        assert (
                            (9 if place == k else local + 1) in g.visible()
                        ) == expected
            conversation(t, h["leader"], "convite-" + h["name"], True)
            g.press(2, 2, 80)
            check(t)
            assert g.flag(h["won"])
            record("recusa", h["name"])
        assert len(report["cases"]) == 120

    def duel(i):
        h = homes[i]
        t = tuple(h["home"])
        if i == 11:
            # Primeiro desafio real com zero insígnias e os gatilhos da história ativos.
            for base in (0xB5D, 0x1AB0, 0x1040):
                for j in range(8):
                    flag(base + j, False)
            for n in (h["won"], 0x500 + h["opponent"]):
                flag(n, False)
            k = tuple(h["gym"])
            conversation(k, LEADERS[i], "desafio", True)
            finish_battle(g)
            assert g.flag(h["won"]) and g.flag(0x1AB3)
            record("primeira vitória", h["name"])
            x, y = h["door"]
            goto(tuple(h["town"]), (x, y + 1))
            g.press(64, 14, 170)
            check(t)
            photo("chegada")
            assert h["leader"] in g.visible()
            report["continue"] = g.save_continue(folder / "em-casa.sav")
            check(t)
            assert h["leader"] in g.visible()
            photo("continue")
        else:
            flag(h["won"], True)
        conversation(t, h["leader"], "convite", True)
        g.press(1, 3, 310)
        assert c.read16(0x0200081A) == h["opponent"]
        assert (c.read32(0x020000C8) & 1) == int(i == 6)
        photo("revanche")
        finish_battle(g)
        assert g.flag(h["won"]) and c.read8(0x2000148) == 1
        check(t)
        photo("volta")
        record("revanche vencida", h["name"])
        conversation(t, h["leader"], "outra-vez", True)
        g.press(2, 2, 80)
        check(t)

    def migrate():
        # Saves legítimos gerados pelo menu da base #327. A releitura na ROM
        # nova deve colocar o jogador em chão livre, sem correções de RAM.
        nonlocal g
        old = folder / "anterior.gba"
        from gen1_4_downloads import rom_at_layer

        old.write_bytes(rom_at_layer(ROOT, ed, "gen1-4-water-path-original"))
        for k, xy, dest in [
            ((37, 6), (14, 34), (14, 37)),
            ((37, 6), (17, 30), (17, 30)),
            ((37, 10), (25, 41), (25, 40)),
            ((0, 2), (38, 11), (38, 15)),
            ((37, 8), (15, 3), (14, 5)),
            ((0, 7), (43, 39), (43, 42)),
        ]:
            c.stop()
            g = FireRun(c, old, seed, folder, 0x081A7A31)
            goto(k, xy)
            tag = f"{k[0]}-{k[1]}-{xy[0]}"
            path = folder / (tag + ".sav")
            g.save_continue(path)
            photo(tag + "-antes")
            c.stop()
            g = FireRun(c, rom.resolve(), path, folder, 0x081A7A31)
            photo(tag + "-agora")
            record("Continue", k, xy, dest)
            check(k, dest)
        old.unlink()

    try:
        {
            "retomada": migrate,
            "portas": doors,
            "escadas": upstairs,
            "moradores": residents,
            "lideres": leaders,
            "erika": lambda: duel(11),
            "gemeos": lambda: duel(6),
        }[mode]()
        with ZipFile(output / ed / (mode + ".zip"), "w", ZIP_DEFLATED) as z:
            for p in sorted(folder.iterdir()):
                if p.name != "loaded.sav":
                    z.write(p, p.name)
            z.writestr("resultado.json", json.dumps(report, indent=2))
    except Exception:
        photo("falha")
        raise
    finally:
        c.stop()


if __name__ == "__main__":
    prove(*map(Path, sys.argv[1:4]), *sys.argv[4:])
