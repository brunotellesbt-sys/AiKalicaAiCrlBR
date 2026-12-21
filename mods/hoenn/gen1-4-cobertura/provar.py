"""Ensaios do prédio, presentes, Continue e revanche em mGBA."""

import ctypes
import json
import sys
from hashlib import sha256
from pathlib import Path
from runpy import run_path
import subprocess
from struct import pack

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [
    str(HERE),
    str(ROOT / "tools/porymap"),
    str(ROOT / "tools/hoenn"),
    str(ROOT / "Aqui/provas-gen1-4/ia4"),
    str(HERE.parent / "gen1-4-fire-emerald"),
]
from batalha import finish_battle
from campanha import Campaign
from plantas_ever_grande import FLOORS, TOWN, OLD, SHOP

FireRun = run_path(str(HERE.parent / "gen1-4-fire-emerald/provar.py"))["FireRun"]


def prove(lib, roms, output, ed, mode):
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder = output / ed / mode
    folder.mkdir(exist_ok=True, parents=True)
    seed = ROOT / "Aqui/provas-gen1-4/ia3/recifes-vermilion" / ed / "areia-antes.sav"
    rom = roms / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    g = FireRun(c, rom.resolve(), seed, folder, 0x081A7A31)
    g.initial_party = bytes(c.read8(0x020365CC + x) for x in range(600))
    q = Campaign(rom.read_bytes())
    first, second, third, top = FLOORS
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
        for _ in range(20):
            g.press(1, 2, 85)
            if g.unlocked():
                break
        check(t)

    def inspect_mon(pc):
        # Usar somente no emulador após a conclusão do evento. GetBoxMonData2
        # lê equipe e PC no mesmo formato. A sonda não entra no cartucho.
        obj, probe = folder / "ler.o", folder / "ler.bin"
        subprocess.run(["arm-none-eabi-as", HERE / "ler.s", "-o", obj], check=True)
        subprocess.run(
            ["arm-none-eabi-objcopy", "-O", "binary", obj, probe], check=True
        )
        dest, addr, ctx = 0x203B1E0, 0x203AF00, 0x30017D0
        for i, value in enumerate(probe.read_bytes()):
            c.write8(addr + i, value)
        mon = c.read32(0x30052D8) + 4 + 80 if pc else 0x20365CC + 100
        c.write32(dest, mon)
        payload = b"\x23" + pack("<I", addr | 1) + b"\x02"
        c.write32(ctx, 0x100)
        for i, value in enumerate(payload):
            c.write8(ctx + 16 + i, value)
        c.write32(ctx + 8, ctx + 16)
        c.write8(ctx - 4, 1)
        c.write8(ctx - 3, 0)
        c.frames(12, 0)
        row = [c.read32(dest + i * 4) for i in range(9)]
        row[2] %= 25
        check(top)
        record("espécie, shiny, natureza, IVs", row)
        assert row == [374, 1, 3, 31, 31, 31, 31, 31, 31], row

    def receive(pc, full=False):
        # O save de ensaio já tem o primeiro espaço da Box 1 ocupado.
        if full:
            start = c.read32(0x30052D8) + 4
            for j in range(420):
                for n in range(0, 80, 4):
                    c.write32(start + j * 80 + n, c.read32(0x20365CC + n))
        if not pc:
            for j in range(100, 600):
                c.write8(0x20365CC + j, 0)
            c.write8(0x20365C4, 1)
        flag(0x1042, False)
        flag(0xB5A, False)
        flag(0x12A, False)
        flag(968, False)
        goto(top, (12, 7))
        assert 1 not in g.visible() and 2 not in g.visible()
        photo("antes-da-liga")
        flag(0x1042, True)
        flag(0xB5A, True)
        goto(third, (1, 2))
        g.press(64, 14, 170)
        check(top)
        goto(top, (12, 7))
        assert {1, 2, 4} <= g.visible()
        photo("cobertura")
        for accept in [False, True]:
            conversation(top, 2, "bola", True)
            g.press(1, 3, 125)
            photo("adamant")
            g.press(1, 3, 125)
            photo("escolha")
            g.press(1 if accept else 2, 3, 128)
            photo("entrega" if accept else "recusa")
            for j in range(12):
                if g.unlocked():
                    break
                g.press(2, 3, 128)
                if pc and j == 2 and accept:
                    photo("destino")
            check(top)
            success = accept and not full
            assert g.flag(0x12A) == g.flag(968) == success
            assert (2 not in g.visible()) == success
            record("aceite" if accept else "recusa", success)
        if full:
            return
        inspect_mon(pc)
        report["continue"] = g.save_continue(folder / "presente.sav")
        check(top, (12, 6))
        inspect_mon(pc)
        goto(third, (1, 2))
        g.press(64, 14, 170)
        goto(top, (12, 7))
        assert g.flag(0x12A) and g.flag(968) and 2 not in g.visible()
        photo("sem-duplicar")
        if not pc:
            for i, key in enumerate([8, 128, 1, 128, 1, 1, 16]):
                g.press(key, 2, 85)
                if i == 5:
                    photo("ficha")
                if i == 6:
                    photo("atributos")

    def duel():
        flag(0x1042, True)
        conversation(top, 1, "convite", True)
        g.press(1, 3, 310)
        assert c.read16(0x0200081A) == 1762
        photo("revanche")
        finish_battle(g)
        check(top)
        assert g.flag(0x1042) and c.read8(0x2000148) == 1
        photo("volta")
        record("revanche vencida", 1762)

    def indoor():
        for x, dest in ((14, first), (21, SHOP)):
            goto(TOWN, (x, 49))
            g.press(64, 14, 170)
            check(dest)
            record("porta", x)
            photo("entrada-" + str(x))
            g.press(128, 14, 180)
            check(TOWN, (x, 49))
        for k, x, dest in [
            (first, 3, second),
            (second, 1, third),
            (third, 1, top),
            (top, 1, third),
            (third, 3, second),
            (second, 3, first),
        ]:
            goto(k, (x, 2))
            g.press(64, 14, 170)
            check(dest)
            record("escada", k, dest)
        for k, f, tag in [
            (first, 0x1B3E, "full-restore"),
            (second, 0x1B3F, "max-revive"),
        ]:
            flag(f, False)
            conversation(k, 1, tag)
            assert g.flag(f)
            conversation(k, 1, tag + "-outra-vez")
            conversation(k, 2, tag + "-familia")
            record(tag, f)
        conversation(third, 1, "metal")
        conversation(third, 2, "baixo")
        conversation(top, 4, "familia")
        for n in [3, 5]:
            conversation(top, n, "colecao-" + str(n))
        c.write16(c.read32(0x30052CC) + 0x2198 + 2 * 0xC6, 1)
        goto(OLD, (7, 6))
        assert g.var(0x40C6) == 2 and all(g.flag(n) for n in [0x12E, 0x314, 0x3AD])
        assert g.visible() == {1, 255}
        conversation(OLD, 1, "mudanca")
        record("missão antiga", g.var(0x40C6))
        goto(SHOP, (3, 3))
        g.press(32, 2, 16)
        g.press(1, 2, 130)
        assert not g.unlocked()
        g.press(1, 2, 130)
        photo("loja")
        record("balcão")

    def migration():
        nonlocal g
        from gen1_4_downloads import rom_at_layer

        old = folder / "anterior.gba"
        old.write_bytes(rom_at_layer(ROOT, ed, "gen1-4-ever-grande"))
        try:
            for k, xy, name in [
                (TOWN, (17, 44), "fachada"),
                (TOWN, (14, 49), "porta"),
                (first, (3, 6), "primeiro"),
                (second, (3, 6), "segundo"),
                (OLD, (5, 6), "mossdeep"),
                (SHOP, (3, 6), "loja"),
            ]:
                for version, file in [("antes", old), ("depois", rom)]:
                    c.stop()
                    g = FireRun(c, file.resolve(), seed, folder, 0x081A7A31)
                    goto(k, xy)
                    c.frames(190, 0)
                    photo(name + "-" + version)
                    if version != "antes" or k not in (first, second, OLD):
                        continue
                    path = folder / (name + ".sav")
                    g.save_continue(path)
                    c.stop()
                    g = FireRun(c, rom.resolve(), path, folder, 0x081A7A31)
                    check(k, xy)
                    assert c.read16(c.read32(0x30052CC) + 0x32) == q.lids[k]
                    assert g.visible() == ({1, 255} if k == OLD else {1, 2, 255})
                    photo(name + "-continue")
                    record("Continue", name)

            # Um save da antiga casa pode ter a entrega registrada. O líder
            # e a bola têm condições independentes mesmo após a mudança.
            flag(0x1042, True)
            for league, taken, name in [
                (False, False, "ginasio-sem-liga"),
                (True, True, "recebido-em-mossdeep"),
            ]:
                flag(0xB5A, league)
                flag(0x12A, taken)
                flag(968, False)
                goto(third, (1, 2))
                g.press(64, 14, 170)
                check(top)
                goto(top, (12, 7))
                assert 1 in g.visible() and 2 not in g.visible()
                assert g.flag(0x12A) == taken and g.flag(968)
                photo(name)
                record(name, league, taken)
        finally:
            old.unlink(missing_ok=True)

    try:
        {
            "predio": indoor,
            "legado": migration,
            "revanche": duel,
            "equipe": lambda: receive(False),
            "pc": lambda: receive(True),
            "cheio": lambda: receive(True, True),
        }[mode]()
        (folder / "resultado.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n"
        )
    except Exception:
        photo("falha")
        raise
    finally:
        c.stop()


if __name__ == "__main__":
    prove(*map(Path, sys.argv[1:4]), *sys.argv[4:])
