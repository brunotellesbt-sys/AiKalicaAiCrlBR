"""Percursos curtos de Circuit Town pelo mGBA, usando o menu de Continue."""

import ctypes
from hashlib import sha256
import json
from pathlib import Path
import sys
from runpy import run_path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools/hoenn"))
sys.path.insert(0, str(HERE.parent / "gen1-4-fire-emerald"))
FireRun = run_path(str(HERE.parent / "gen1-4-fire-emerald/provar.py"))["FireRun"]

ROUTE = (37, 44)
PC = (45, 5)
BILL = (51, 5)
PORT = (64, 10)


def run(core, base, result, edition, out):
    dest = out / edition
    dest.mkdir(parents=True)
    hashes = json.loads((HERE / "manifest.json").read_bytes())[edition]
    stamps = {}

    def photo(name):
        frame = Image.frombytes(
            "RGBA", (240, 160), ctypes.string_at(core.image(), 240 * 160 * 4)
        ).convert("RGB")
        frame.save(dest / (name + ".png"))
        stamps[name] = [g.location(), g.position(), sha256(frame.tobytes()).hexdigest()]

    def place(x, y):
        # Somente o início de cada recorte é preparado. As interações, as
        # transições entre mapas e a gravação passam pelos comandos do jogo.
        g.warp(ROUTE, x, y)
        core.frames(95, 0)

    def expect(location, xy):
        assert (g.location(), g.position(), g.unlocked()) == (location, xy, True), (
            location,
            xy,
            g.location(),
            g.position(),
            g.unlocked(),
        )

    def door(map_id, entrance, tag):
        pos = g.position()
        for _ in range(2):
            g.press(64, 11, 200)
            if g.location() == map_id:
                break
        expect(map_id, entrance)
        photo(tag)
        g.press(128, 10, 200)
        expect(ROUTE, pos)

    def interact():
        g.press(64, 2, 18)
        g.press(1, 2, 170)
        assert not g.unlocked()

    with TemporaryDirectory() as temp:
        folder = Path(temp)
        seed = folder / "start.sav"
        with ZipFile(
            ROOT
            / f"Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{edition}.zip"
        ) as z:
            seed.write_bytes(z.read("A/lilycove.sav"))
        for tag, source, key in (
            ("antes", base, "parent_sha256"),
            ("depois", result, "rom_sha256"),
        ):
            rom = source / f"Pokemon-Journey-Gen1-4-{edition}.gba"
            assert sha256(rom.read_bytes()).hexdigest() == hashes[key]
            g = FireRun(core, rom.resolve(), seed, folder, 0x081A7A31)
            # Preparar o passeio depois da luta em (42,5), só na bateria de teste.
            assert [core.read8(0x0837FA21 + i) for i in range(5)] == [
                0x5C,
                4,
                0,
                0x79,
                3,
            ]
            flag = 0x500 + 0x379
            addr = core.read32(0x030052CC) + 0x1E30 + flag // 8
            core.write8(addr, core.read8(addr) | (1 << (flag % 8)))
            for x, y, area in (
                (47, 6, "praca"),
                (51, 6, "bill"),
                (57, 7, "passeio"),
                (60, 10, "lago"),
                (64, 10, "porto"),
            ):
                place(x, y)
                photo(f"{tag}-{area}")
            if tag == "antes":
                core.stop()
        place(42, 6)
        g.walk("right", 3)
        g.walk("up", 1)
        expect(ROUTE, PC)
        interact()
        g.press(1, wait=90)
        assert not g.unlocked()
        photo("pc")
        g.resume_walk()
        expect(ROUTE, PC)
        g.walk("down", 1)
        g.walk("right", 3)
        g.walk("up", 1)
        expect(ROUTE, (48, 5))
        interact()
        photo("placa")
        g.press(1, wait=140)
        photo("casa")
        g.resume_walk()
        g.walk("right", 3)
        expect(ROUTE, BILL)
        door((62, 0), (7, 9), "interior-bill")
        g.walk("down", 1)
        g.walk("right", 9)
        g.walk("down", 4)
        g.walk("right", 4)
        expect(ROUTE, PORT)
        door((76, 48), (11, 14), "interior-porto")
        g.walk("down", 5)
        expect(ROUTE, (64, 15))
        photo("cais")
        g.walk("up", 5)
        g.walk("left", 4)
        g.walk("up", 4)
        g.walk("left", 9)
        expect(ROUTE, (51, 6))
        stamps["save"] = g.save_continue(dest / "praca.sav")
        core.frames(95, 0)
        expect(ROUTE, (51, 6))
        photo("continue")
        g.walk("left", 9)
        expect(ROUTE, (42, 6))
        place(67, 15)
        assert core.read8(0x02001560) & 8
        g.walk("left", 1)
        expect(ROUTE, (66, 15))
        photo("surf")
        g.walk("left", 1)
        core.frames(75, 0)
        assert not core.read8(0x02001560) & 8
        expect(ROUTE, (65, 15))
        photo("desembarque")
        core.stop()
    (dest / "resultado.json").write_text(
        json.dumps(dict(rom=hashes["rom_sha256"], provas=stamps), indent=2) + "\n"
    )
    print(edition, "PC, placa, portas, cais, Continue e retorno", flush=True)


if __name__ == "__main__":
    lib, base, result, out = map(Path, sys.argv[1:])
    core = ctypes.CDLL(str(lib.resolve()))
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    for ed in ("Normal", "Hard"):
        run(core, base, result, ed, out)
