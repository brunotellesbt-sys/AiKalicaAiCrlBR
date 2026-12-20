"""Presença, trava e diálogo do rival por insígnias, com o núcleo mGBA."""
import ctypes, json, sys
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from runpy import run_path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sea = run_path(str(ROOT / "mods/hoenn/gen1-4-sea31/provar.py"))
field = sea["field"]

SITES = (((37, 5), (23, 32), 32), ((0, 1), (26, 15), 64),
         ((37, 46), (27, 6), 16), ((76, 17), (12, 42), 16))
BADGES = [base+i for base in (0xB5D, 0x1AB0, 0x1040) for i in range(8)]
LIMITS = (6, 10, 14, 17)


def run(lib, base, roms, out, ed, i):
    folder = out / ed / str(i)
    folder.mkdir(parents=True, exist_ok=True)
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    seed = folder / "inicio.sav"
    with ZipFile(HERE.parent / f"portos-226/{ed}.zip") as z:
        seed.write_bytes(z.read("Red/inicio.sav"))
    rom = roms / f"Pokemon-Journey-Gen1-4-{ed}.gba"

    def boot(battery, path=rom):
        g = sea["SeaRun"](c, path.resolve(), battery.resolve(), folder, field["FIELD"])
        g.output, g.inputs, g.steps, g.meta = folder, [], [], {}
        g.fast_text()
        c.frames(70, 0)
        return g

    def prepare(total, mask):
        # Somente a bateria de teste. Deixar o ginásio de Slateport em aberto.
        for i, flag in enumerate(BADGES):
            p = c.read32(0x030052CC) + 0x1E30 + flag // 8
            bit = 1 << (flag % 8)
            c.write8(p, (c.read8(p) & ~bit) | (bit if i < total else 0))
        c.write16(c.read32(0x030052D0)+0x9A, 0x6D40 | mask if mask else 0)

    def wins():
        return c.read16(c.read32(0x030052D0)+0x9A)

    def actor():
        return [(c.read16(a+16)-7, c.read16(a+18)-7) for a in range(0x02001590, 0x02001590+16*36, 36)
                if c.read8(a)&1 and c.read16(a+4) == 0x3efd]

    def visit(i):
        loc, xy, key = SITES[i]
        g.warp(loc, *xy)
        c.frames(90, 0)
        g.press(key, 1, 45)
        return actor()

    from jornada import PARTY
    if i == 4:
        from visitas import guest
        profiles = {}
        for hero, expected in (("Red", "MAY"), ("Leaf", "BRENDAN"), ("Brendan", "LEAF"), ("May", "RED")):
            with ZipFile(HERE.parent / f"portos-226/{ed}.zip") as z:
                seed.write_bytes(z.read(f"{hero}/inicio.sav"))
            g = boot(seed)
            prepare(14, 3)
            assert all(not visit(j) for j in (0, 1, 3)) and visit(2) == [(28, 6)]
            g.press(1, 2, 115)
            profiles[hero] = guest(g)
            g.photo(hero)
            assert profiles[hero] == expected, (hero, profiles)
            c.stop()
        (folder / "perfis.json").write_text(json.dumps(profiles, indent=2) + "\n")
        print(ed, profiles)
        return

    label = f"{ed} {i}"
    loc, xy, key = SITES[i]
    target = [(xy[0]+{16:1, 32:-1, 64:0}[key], xy[1]-int(key == 64))]
    threshold = LIMITS[i]
    mask = (1 << i)-1
    before = 0x6D40 | mask if mask else 0
    after = 0x6D40 | mask | (1 << i)
    log = dict(rom=sha256(rom.read_bytes()).hexdigest(), seed=sha256(seed.read_bytes()).hexdigest(),
               site=i, threshold=threshold, target=target, previous=before)

    def passage():
        g.press(key, 7, 85)
        assert g.position() == target[0] and g.unlocked(), (label, g.position(), target)
        g.photo("passagem")

    def gate(blocked, prefix):
        g.warp((0, 1), 13, 22)
        g.press(64, 7, 150)
        if blocked:
            assert not g.unlocked() and g.location() == (0, 1)
            for part in ("trava", "destino", "ponto"):
                g.photo(prefix + "-" + part)
                g.press(1, 2, 110)
            assert g.unlocked() and g.location() == (0, 1)
        else:
            c.frames(170, 0)
            assert g.location() == (87, 4), (g.location(), g.position())
            g.photo(prefix + "-aberta")

    # Abrir na edição anterior e gravar diante do atendente antigo.
    g = boot(seed, base / rom.name)
    prepare(threshold-1, mask)
    assert visit(i) == target
    g.photo("atendente")
    battery = folder / "anterior.sav"
    log["old"] = g.save_continue(battery)
    g.press(key, 1, 40)
    for _ in range(2):
        g.press(1, 2, 110)
    g.photo("antigo")
    c.stop()
    g = boot(battery)
    assert not actor() and wins() == before
    g.photo("sem-atendente")
    passage()
    log["before"] = [visit(j) for j in range(4)]
    assert not any(log["before"])
    prepare(threshold, mask)
    log["active"] = [visit(j) for j in range(4)]
    assert log["active"] == [target if j == i else [] for j in range(4)]
    assert visit(i) == target
    g.photo("rival")
    g.press(1, 2, 100)
    assert not g.unlocked()
    g.photo("direto")
    g.press(2, 2, 110)
    g.photo("recusa")
    g.chat()
    log["declined"] = g.save_continue(folder / "recusa.sav")
    g.photo("continue")
    assert actor() == target and wins() == before
    gate(True, "antes")
    assert visit(i) == target
    # O jogador entra com um único Pokémon a 1 PS para reproduzir a derrota.
    for k in range(6):
        c.write16(PARTY + 100*k + 86, int(k == 3))
    report = g.fight("derrota", move_selector=lambda c: 1)  # Flare Blitz, com recuo
    assert report["resultado"] == 2 and wins() == before
    log["loss"] = report["treinador"]
    gate(True, "derrota")
    assert visit(i) == target
    log["retry"] = g.save_continue(folder / "revanche.sav")
    assert actor() == target and wins() == before
    g.photo("revanche")
    g.press(key, 1, 42)
    report = g.fight("vitoria")
    assert report["resultado"] == 1 and wins() == after, (wins(), report["resultado"])
    assert not actor()
    log["win"] = report["treinador"]
    log["victory"] = g.save_continue(folder / "vitoria.sav")
    log["saved"] = wins()
    assert not actor() and wins() == after
    log["after"] = [visit(j) for j in range(4)]
    assert not any(log["after"])
    visit(i)
    passage()
    gate(False, "vitoria")
    if i == 0:
        prepare(17, 0b1010)
        assert visit(0) == target and not any(visit(j) for j in (1, 2, 3))
        assert wins() == 0x6D4A
    (folder / "marco.json").write_text(json.dumps(log, indent=2) + "\n")
    c.stop()
    print(label, "OK", flush=True)


if __name__ == "__main__":
    run(*(Path(s).resolve() for s in sys.argv[1:5]), sys.argv[5], int(sys.argv[6]))
