"""Casos dirigidos de campo. O progresso preparado só existe nas cópias de teste."""
import ctypes
from hashlib import sha256
import json
import os
from pathlib import Path
from runpy import run_path
import sys
from zipfile import ZipFile, ZIP_DEFLATED

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sea = run_path(str(HERE.parent / "gen1-4-ever-grande/provar.py"))
build = run_path(str(HERE / "montar.py"))


def run(lib, base, current, out, ed):
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder = out / ed
    folder.mkdir(exist_ok=True, parents=True)
    seed = folder / "inicio.sav"
    with ZipFile(ROOT / f"Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{ed}.zip") as z:
        seed.write_bytes(z.read("A/lilycove.sav"))
    file = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    rom = current / file
    log = {"edicao": ed, "antes": sha256((base/file).read_bytes()).hexdigest(),
           "depois": sha256(rom.read_bytes()).hexdigest()}

    def boot(path, battery):
        g = sea["SeaRun"](c, path.resolve(), battery.resolve(), folder, sea["field"]["FIELD"])
        g.output, g.inputs, g.steps, g.meta = folder, [], [], {}
        g.fast_text()
        c.frames(80, 0)
        return g

    def flag(f, on):
        p = c.read32(0x030052cc) + 0x1e30 + f//8
        bit = 1 << (f % 8)
        c.write8(p, (c.read8(p) & ~bit) | (bit if on else 0))

    def var(n, v):
        c.write16(c.read32(0x030052cc)+0x2198+2*(n-0x4000), v)

    def prepare(total, visits=0, mask=0):
        for i, f in enumerate([base+j for base in (0x1040, 0xb5d, 0x1ab0) for j in range(8)]):
            flag(f, i < total)
        c.write16(c.read32(0x030052d0)+0x9a, 0x6d40 | mask)
        var(0x40ff, visits)
        var(0x40fe, 0)
        var(0x40e5, 0)

    def actors(sprite):
        return [(c.read16(p+16)-7, c.read16(p+18)-7)
                for p in range(0x02001590, 0x02001590+16*36, 36)
                if c.read8(p)&1 and c.read16(p+4) == sprite]

    def photo(name):
        log[name] = [g.location(), g.position(), c.read16(0x02001506), g.unlocked(),
                     actors(0x104), actors(0x3efd)]
        Image.frombytes("RGBA", (240, 160), ctypes.string_at(c.image(), 240*160*4)).convert(
            "RGB").save(folder/f"{name}.png")

    def place(m, x, y, label):
        g.warp(divmod(m, 256), x, y+1)
        c.frames(170, 0)
        g.press(64, 1, 32)
        photo(label)

    def gate(label, expected):
        location = g.location(), g.position()
        assert (location[1][0], location[1][1]-1) in actors(0x104), label
        g.press(64, 9, 104)
        if g.unlocked():  # Na escada do laboratório, conversar com o guia.
            g.press(1, 2, 90)
        assert location == (g.location(), g.position()) and not g.unlocked(), label
        photo(label)
        assert c.read16(0x02001506) == expected, (label, log[label])
        g.chat()

    def save(tag):
        sym = sea["SYM"]
        g.press(8, 2, 110)
        count = c.read8(sym["sNumStartMenuActions"])
        actions = [c.read8(sym["sCurrentStartMenuActions"] + i) for i in range(count)]
        index, = [i for i, action in enumerate(actions)
                  if c.read32(sym["sStartMenuItems"] + action * 8 + 4) & ~1 == 0x0821DF28]
        for _ in range(count):
            if c.read8(sym["sStartMenuCursorPos"]) == index:
                break
            g.press(128, 2, 20)
        g.press(1, 2, 120)
        g.press(1, 2, 150)
        g.press(1, 2, 700)
        battery = folder / f"{tag}.sav"
        assert c.export_save(os.fsencode(battery))
        c.stop()
        return boot(rom, battery)

    g = boot(base/file, seed)
    prepare(6, 0x209)
    place(0x252c, 53, 5, "circuit-antes")
    prepare(1)
    place(0x2504, 27, 13, "lavender-antes")
    g = save("legado")
    photo("lavender-depois")
    gate("eren", 25)
    prepare(1, 1)
    place(0x2504, 27, 13, "lavender-livre")
    assert (27, 13) not in actors(0x104)
    g.press(64, 17, 120)
    assert g.location() == (87, 0) and g.unlocked()
    photo("entrada")
    prepare(6, 0x209)
    place(11, 8, 17, "dewford")
    gate("guia-dewford", 33)
    place(0x2603, 11, 6, "carvalho")
    gate("guia-carvalho", 33)
    place(0x252c, 53, 5, "circuit-depois")
    g = save("circuit")
    assert actors(0x3efd) == [(53, 5)]
    photo("circuit-continue")
    g.press(64, 1, 21)
    g.press(1, 2, 90)
    photo("desafio")
    report = g.fight("circuit")
    log["vitoria"] = [report["resultado"], c.read16(c.read32(0x030052d0)+0x9a)]
    assert log["vitoria"] == [1, 0x6d41] and not actors(0x3efd), log["vitoria"]
    place(11, 8, 17, "segunda-pendencia")
    gate("guia-ciclismo", 37)
    var(0x409d, 0xc17f)
    place(11, 8, 17, "terceira-pendencia")
    gate("guia-cerulean", 38)
    var(0x40a1, 0xc1ff)
    place(11, 8, 17, "dewford-livre")
    assert (8, 17) not in actors(0x104)
    for i, (m, x, y) in enumerate(build["STOPS"][1:], 1):
        prepare((6, 10, 14, 17)[i], 0x3fff, (1 << i)-1)
        place(m, x, y, f"rival-{i+1}")
        assert actors(0x3efd) == [(x, y)]
    # Isolar os últimos capítulos na mesma porta, sem jogar as Ligas.
    prepare(22, 0x3fff, 15)
    for f in (0x6f, 0x70, 0x81, 0x8b, 0x8f, 0x95, 0xbd, 0x181b, 0x183c, 0x1165,
              0x19f5, 0x116f, 0x1050, *range(0x500, 0xb40)):
        flag(f, True)
    for n, value in ((0x4098, 1), (0x409f, 3), (0x40b3, 1), (0x4159, 1), (0x416b, 1),
                     (0x40ca, 2), (0x409b, 8), (0x40e5, 4), (0x407f, 0x6d67), (0x4083, 0)):
        var(n, value)
    flag(0xbe0, False)
    flag(0xb20, False)
    place(11, 8, 17, "final")
    gate("patrulha", 66)
    flag(0xb20, True)
    gate("navio", 51)
    var(0x40fe, 7)
    gate("porygon", 58)
    var(0x4083, 8)
    place(11, 8, 17, "final-livre")
    assert (8, 17) not in actors(0x104)
    c.stop()
    (folder/"controle.json").write_text(json.dumps(log, indent=2)+"\n")
    with ZipFile(out / f"{ed}.zip", "w", ZIP_DEFLATED) as z:
        for p in sorted(folder.iterdir()):
            if p.suffix in (".png", ".json") or p.name in ("legado.sav", "circuit.sav"):
                z.write(p, p.name)
    print(ed, log["depois"], "OK")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:5]), sys.argv[5])
