"""Exercise the native rival, access card, Giovanni and a full restart on both sides."""

import argparse
import ctypes
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "chamada-portos"))
from visitas import AQUI, FIELD, LEFT, UP, A, Regional, digest
from seguir import DOWN
from jornada import PARTY

CITY = (37, 10)
LOBBY = (35, 47)


def special(g, index):
    # Ask the game's script interpreter for its own permission, without setting a story flag.
    c = g.c
    context = Regional.warp.__globals__["CONTEXT"]
    assert g.unlocked()
    c.write16(0x02001506, 0x5555)
    c.write32(context, 0x100)
    for i, b in enumerate((0x25, index, 2, 2)):
        c.write8(context + 16 + i, b)
    c.write32(context + 8, context + 16)
    c.write8(context - 4, 1)
    c.write8(context - 3, 0)
    c.frames(30, 0)
    n = c.read16(0x02001506)
    assert g.unlocked() and n in (0, 1), n
    return bool(n)


def record(g, name):
    flags = [g.flag(i) for i in (0x181B, 0x181C, 0x1984, 0x1A2B)]
    row = dict(
        name=name,
        screen=g.photo(name),
        flags=flags,
        actors=g.actors(),
        rival=g.var(0x415C),
        badges=g.progress()["insignias"],
        free=g.unlocked(),
    )
    print(
        name, flags, row["rival"], g.location(), g.position(), g.unlocked(), g.actors(), flush=True
    )
    g.steps.append(row)
    return row


def street(g, name, occupied, won):
    g.locate(CITY, (24, 16))
    row = record(g, name)
    assert row["flags"][:2] == [won, not won]
    ids = [int(n) for n in g.actors()]
    assert any(1 <= n <= 8 for n in ids) == occupied
    assert any(9 <= n <= 14 for n in ids) != occupied
    row["silph"] = special(g, 0x76)
    row["archie"] = special(g, 0x77)
    assert (row["silph"] and not won) == occupied
    assert not row["archie"] or won
    return row


def reload(g, name):
    old = g.state()
    sha = g.save_continue(g.folder / (name + ".sav"))
    g.c.frames(110, 0)
    row = record(g, name)
    row["save"] = sha
    assert g.unlocked() and old == g.state()
    return row


def story(g):
    street(g, "ocupada", True, False)
    g.heal()
    g.locate((35, 53), (3, 5))
    assert g.actors()["1"] == [2, 6] and not g.var(0x415C)
    g.walk(LEFT)
    record(g, "rival-7f")
    assert not g.unlocked()
    outcome = g.fight("rival")
    assert outcome["treinador"] == 1188 and outcome["resultado"] == 1 and g.var(0x415C)
    g.heal()
    g.locate((35, 53), (3, 5))
    g.walk(LEFT)
    record(g, "revisita-7f")
    assert g.unlocked() and "1" not in g.actors()
    assert not g.flag(0x1984)
    g.face((35, 51), (22, 20), DOWN)
    record(g, "cartao")
    g.chat()
    assert g.flag(0x1984)
    street(g, "abandono", True, False)
    g.face((35, 57), (5, 18))
    g.chat()
    assert g.flag(0x1A2B)
    reload(g, "porta-continue")
    for attempt in ("derrota", "vitoria"):
        if attempt == "derrota":
            # Exercise a real blackout. Only one party member starts with one HP.
            for i in range(6):
                g.c.write16(PARTY + 100 * i + 86, int(i == 1))
        else:
            g.heal()
            g.locate((35, 57), (5, 18))
        row = record(g, attempt + "-porta")
        assert row["flags"] == [False, True, True, True]
        for _ in range(5):
            if not g.unlocked():
                break
            g.walk(UP)
        assert g.position() == (5, 15)
        outcome = g.fight(attempt)
        assert outcome["treinador"] == 1103
        assert outcome["resultado"] == (2 if attempt == "derrota" else 1)
        if attempt == "derrota":
            street(g, "volta-derrota", True, False)
            reload(g, "derrota-continue")
    assert g.flag(0x181B)
    reload(g, "vitoria-continue")
    street(g, "libertada", False, True)
    reload(g, "rua-continue")
    g.locate(LOBBY, (3, 8))
    g.press(UP, 1, 20)
    g.press(A, 2, 110)
    assert not g.unlocked()
    record(g, "agradecimento")
    g.chat()


def after_badge(g):
    assert g.progress()["insignias"][1].bit_count() == 7
    street(g, "setima", False, True)
    for y in (5, 4):
        g.locate((35, 53), (3, y))
        assert not g.var(0x415C)  # This old save skipped the rival.
        g.walk(LEFT)
        record(g, f"sem-rival-{y}")
        assert g.unlocked() and "1" not in g.actors() and not g.var(0x415C)
        assert g.position() == (2, y)


def alliance(g):
    assert street(g, "hoenn", False, True)["archie"]
    g.heal()
    g.locate((24, 36), (17, 43))
    g.walk(UP)
    record(g, "kyogre")
    outcome = g.fight("archie")
    assert outcome["treinador"] == 1548 and outcome["resultado"] == 1
    assert g.flag(0x81) and g.flag(0x3C7) and g.flag(0x181B)
    assert g.var(0x40A2) == 1 and g.location() == (0, 43)
    reload(g, "alianca-continue")
    street(g, "apos-alianca", False, True)


def execute(core, rom, out, ed, seed, case):
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as t:
        path = Path(t) / "seed.sav"
        with ZipFile(AQUI / f"provas-ia2-gen1-4/campanha-v11/{ed}.zip") as z:
            path.write_bytes(z.read(seed + ".sav"))
        g = Regional(core, rom.resolve(), path, path.parent, FIELD)
        g.output, g.inputs, g.steps, g.meta = (
            out,
            [],
            [],
            dict(rom=digest(rom), seed=seed, sha256=digest(path)),
        )
        try:
            g.fast_text()
            case(g)
            g.write()
        except Exception:
            record(g, "falha")
            g.write()
            raise
        finally:
            core.stop()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("bridge", type=Path)
    cli.add_argument("roms", type=Path)
    cli.add_argument("out", type=Path)
    cli.add_argument("edition", choices=("Normal", "Hard"))
    args = cli.parse_args()
    core = ctypes.CDLL(str(args.bridge.resolve()))
    core.read32.restype = ctypes.c_uint32
    core.image.restype = ctypes.c_void_p
    ed = args.edition
    rom = args.roms / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    execute(core, rom, args.out / ed / "missao", ed, "A/vinteum/reencontro-2", story)
    execute(core, rom, args.out / ed / "setima", ed, "A/kanto8/insignia-22", after_badge)
    execute(core, rom, args.out / ed / "alianca", ed, "A/casa/dive", alliance)
