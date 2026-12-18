"""Salvar no par antigo e reabrir diretamente no atual."""

from pathlib import Path
import ctypes, json, sys
import tempfile
from jogar import Trip, Coast, FIELD, Campaign, bridge, digest
from travessias import AVATAR, members, badges, image, grid_word

# Posições nos trechos substituídos e controles de terreno conservado.
SAMPLES = [
    ((93, 9), (38, 34), (21, 32)),
    ((95, 85), (2, 12), (3, 4)),
    ((93, 60), (2, 10), (2, 4)),
    ((95, 91), (3, 24), (4, 4)),
    ((93, 93), (3, 11), (11, 20)),
    ((94, 16), (3, 2), (20, 2)),
    ((94, 28), (6, 25), (20, 25)),
    ((94, 73), (1, 1), (3, 1)),
    ((94, 30), (12, 4), (12, 4)),
    ((94, 55), (11, 10), (11, 10)),
    ((93, 79), (11, 10), (11, 10)),
    ((94, 2), (21, 6), (21, 6)),
]


def test(lib, base, final, output, ed):
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    c = bridge(lib)
    c.read32.restype = ctypes.c_uint32
    source = Path(f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav")
    dest = output / ed / "legado"
    dest.mkdir(exist_ok=True, parents=True)
    old, new = base / name, final / name
    a, b = Coast(old.read_bytes()), Coast(new.read_bytes())
    results = []
    for k, xy, goal in SAMPLES:
        tag = "%d-%d" % k
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)

            def boot(rom, battery):
                g = Trip(c, rom.resolve(), battery, tmp, FIELD)
                g.buttons = []
                return g

            g = boot(old, source)
            try:
                g.warp(k, *xy)
                assert c.read8(AVATAR) & 31 == 8 and grid_word(c, *xy) == a.word((*k, *xy))
                before = members(c), badges(g)
                image(c).save(dest / (tag + "-antes.png"))
                f = dest / (tag + ".sav")
                g.save_continue(f)
                assert g.pos() == (*k, *xy)
            finally:
                c.stop()
            g = boot(new, f)
            try:
                assert g.pos() == (*k, *goal), (k, g.pos(), goal)
                assert before == (members(c), badges(g))
                assert c.read8(AVATAR) & 31 == 8 and grid_word(c, *goal) == b.word(g.pos())
                image(c).save(dest / (tag + "-depois.png"))
                g.coast, g.out, g.steps, g.track, g.files, g.table = (
                    b,
                    dest,
                    [],
                    [],
                    {},
                    Campaign(new).symbols(),
                )
                c.write16(c.read32(0x030052CC) + 0x2198 + 66, 250)
                for key, back in (("L", "R"), ("R", "L"), ("U", "D"), ("D", "U")):
                    q = b.adjacent(g.pos(), key)
                    if q and q[:2] == k and b.word(q) in (0x1170, 0x114F) and q != (93, 60, 4, 5):
                        g.travel(key + back)
                        break
                else:
                    raise AssertionError(k)
                assert g.pos() == (*k, *goal)
                result = dest / (tag + "-retorno.sav")
                g.save_continue(result)
                assert g.pos() == (*k, *goal) and before == (members(c), badges(g))
                results.append(
                    dict(
                        room=k,
                        old=xy,
                        current=goal,
                        steps=g.steps,
                        source=digest(f.read_bytes()),
                        returned=digest(result.read_bytes()),
                        word=grid_word(c, *goal),
                    )
                )
                print(ed, tag, xy, goal, flush=True)
            finally:
                c.stop()
    (dest / "registro.json").write_text(
        json.dumps(
            dict(before=digest(old.read_bytes()), after=digest(new.read_bytes()), saves=results),
            separators=(",", ":"),
        )
        + "\n"
    )


if __name__ == "__main__":
    test(*map(Path, sys.argv[1:5]), sys.argv[5])
