"""Baterias reais da Rota 97. Do Continue à divisa só com o direcional."""

import ctypes
import json
import sys
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools" / k) for k in ("porymap", "hoenn")]
build = run_path(str(HERE / "montar.py"))
from campanha import Campaign

FIRE = HERE.parent / "gen1-4-fire-emerald"
sys.path.insert(0, str(FIRE))
FireRun = run_path(str(FIRE / "provar.py"))["FireRun"]
PROOF = ROOT / "Aqui/provas-gen1-4/ia3/recifes-vermilion"


def prove(bridge, roms, out, early, ed):
    c = ctypes.CDLL(str(bridge.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    rom = roms / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    data = rom.read_bytes()
    changes = build["cells"](Campaign(build["parent"](data, ed)))
    report = {
        "rom": sha256(data).hexdigest(),
        "baterias": {},
        "travessias": [],
        "bloqueios": [],
        "buffers": [],
        "celulas": len(changes),
    }

    def verify(x, y):
        actual = (*g.location(), *g.position())
        target = (96, 12, x, y) if y < 80 else (37, 36, x + 32, 0)
        assert actual == target and c.read8(0x02001560) & 8 and g.unlocked(), (
            actual,
            target,
        )
        # Conferir a grade efetiva, inclusive a parte restaurada da bateria.
        width, base = c.read32(0x03002610), c.read32(0x03002618)
        for i, j, _, tile in changes:
            if y == 80:
                if j < 73:
                    continue
                i, j = i + 32, j - 80
            actual = c.read16(base + 2 * ((j + 7) * width + i + 7)) & 0xFFFF
            assert actual == tile, (x, y, i, j, hex(actual), hex(tile))

    def photo(name):
        raw = ctypes.string_at(c.image(), 240 * 160 * 4)
        Image.frombytes("RGBA", (240, 160), raw).convert("RGB").save(
            folder / (name + ".png")
        )

    def step(key, x, y):
        start = g.location(), g.position()
        g.press(key, 7, 44)
        if (g.location(), g.position()) == start:
            g.press(key, 7, 44)
        verify(x, y)
        if start[0] != g.location():
            count = c.read16(0x02035B3C)
            assert count == 0, ("Gráficos temporários acumulados", count)
            report["buffers"].append(count)

    def wall(x, y):
        # Duas tentativas para distinguir virar o personagem de um bloqueio.
        for _ in range(2):
            g.press(32 if x == 18 else 16, 7, 44)
            verify(x, y)
        report["bloqueios"].append((x, y))

    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        # Baterias reais guardadas pelo #310. As do canto nordeste
        # foram salvas na Rota 18 com o terreno do #307 e do #308.
        with ZipFile(build["PREVIOUS"] / "provas" / f"{ed}.zip") as previous:
            for version in ("307", "308"):
                save = folder / f"divisa-{version}.sav"
                save.write_bytes(previous.read(save.name))
                report["baterias"]["divisa-" + version] = sha256(
                    save.read_bytes()
                ).hexdigest()
                g = FireRun(c, rom.resolve(), save, folder, 0x081A7A31)
                verify(25, 80)
                photo("canto-" + version)
                c.stop()
            last = folder / "anterior.sav"
            last.write_bytes(previous.read("retorno.sav"))
        # Também cobrir saves do primeiro par do PR, commit 22ae8ed.
        prior = folder / "anterior.gba"
        prior.write_bytes(build["parent"](data, ed))
        first = early / rom.name
        intermediate = folder / "primeira.sav"
        report["primeira_rom"] = sha256(first.read_bytes()).hexdigest()
        for version, source in (("310", prior), ("311", first)):
            g = FireRun(c, source.resolve(), last, folder, 0x081A7A31)
            if version == "311":
                assert (*g.location(), *g.position()) == (96, 12, 23, 75)
                g.save_continue(intermediate)
            c.write16(c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 500)
            for x, y, key in [(24, 75, 16), (25, 75, 16)] + [
                (25, y, 128) for y in range(76, 81)
            ]:
                start = g.location(), g.position()
                g.press(key, 7, 44)
                if start == (g.location(), g.position()):
                    g.press(key, 7, 44)
                assert (*g.location(), *g.position()) == (
                    (96, 12, x, y) if y < 80 else (37, 36, 57, 0)
                )
            save = folder / f"divisa-{version}.sav"
            report["baterias"]["divisa-" + version] = g.save_continue(save)
            c.stop()
            g = FireRun(c, rom.resolve(), save, folder, 0x081A7A31)
            verify(25, 80)
            photo("canto-" + version)
            c.stop()
        prior.unlink()
        for version, old in (
            ("307", PROOF / ed / "mata-antes.sav"),
            ("308", PROOF / ed / "mata-retorno.sav"),
            ("311", intermediate),
            ("310", last),
        ):
            g = FireRun(c, rom.resolve(), old, folder, 0x081A7A31)
            verify(23, 75)
            report["baterias"][version] = sha256(old.read_bytes()).hexdigest()
            photo("continue-" + version)
            if version != "310":
                c.stop()
        try:
            # Apenas repelente na cópia de QA para não interromper a travessia.
            c.write16(c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 500)
            # Passar pelo bloco navegável que recebe um filete de rocha.
            for x in (24, 25):
                step(16, x, 75)
            for y in (74, 73):
                step(64, 25, y)
            for x in (26, 27):
                step(16, x, 73)
            photo("quina")
            for x in (26, 25):
                step(32, x, 73)
            for y in (74, 75):
                step(128, 25, y)
            photo("mata-menor")
            for x in range(24, 17, -1):
                step(32, x, 75)
            wall(18, 75)
            photo("mata-maior")
            for y in range(76, 80):
                step(128, 18, y)
                wall(18, y)
                if y == 77:
                    photo("oeste")
            for x in range(18, 26):
                if x > 18:
                    step(16, x, 79)
                if x == 25:
                    wall(x, 79)
                    photo("leste")
                step(128, x, 80)
                if x in (18, 25):
                    photo("divisa-" + str(x))
                step(64, x, 79)
                report["travessias"].append((x, x + 32))
            for y in range(78, 74, -1):
                step(64, 25, y)
                wall(25, y)
            for x in (24, 23):
                step(32, x, 75)
            report["save"] = g.save_continue(folder / "retorno.sav")
            verify(23, 75)
            photo("retorno")
            (folder / "prova.json").write_text(json.dumps(report, indent=2) + "\n")
        finally:
            c.stop()
        out.mkdir(exist_ok=True, parents=True)
        with ZipFile(out / (ed + ".zip"), "w", ZIP_DEFLATED) as z:
            for p in sorted(folder.iterdir()):
                if p.name != "loaded.sav":
                    z.write(p, p.name)
        print(ed, report, flush=True)


if __name__ == "__main__":
    for ed in ("Normal", "Hard"):
        prove(*map(Path, sys.argv[1:]), ed)
