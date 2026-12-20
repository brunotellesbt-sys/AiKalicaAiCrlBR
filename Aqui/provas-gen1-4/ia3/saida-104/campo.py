"""Percurso por controle no mGBA, da bateria do #299 até Petalburg Coast."""

from hashlib import sha256
import ctypes, json, sys
from pathlib import Path
from runpy import run_path
from zipfile import ZipFile
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
BASE = ROOT / "mods/hoenn/gen1-4-mar-aberto"
api = run_path(str(BASE / "provar.py"))
DIR = api["field"]["DIR"]
A = (0, 19)
B = (93, 93)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def run(lib, base, roms, out, ed, oeste=False):
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder = out / ed
    if oeste:
        folder = folder / "oeste"
    folder.mkdir(parents=True, exist_ok=True)
    file = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    before, after = base / file, roms / file
    seed = folder / "origem.sav"
    if oeste:
        seed = folder.parent / "petalburg.sav"
        orig = json.loads((folder.parent / "campo.json").read_bytes())
        assert digest(seed) == orig["saves"]["petalburg"][1]
        assert digest(after) == orig["rom"]
    else:
        with ZipFile(BASE / f"provas/{ed}.zip") as z:
            seed.write_bytes(z.read("barco-depois.sav"))
    record = dict(
        base=digest(before),
        rom=digest(after),
        inputs=[],
        steps=[],
        views={},
        saves={},
        crossings={},
    )

    def load(path, battery):
        game = api["SeaRun"](
            c,
            path.resolve(),
            battery.resolve(),
            folder.resolve(),
            api["field"]["FIELD"],
        )
        game.output, game.inputs, game.steps, game.meta = (
            folder,
            record["inputs"],
            [],
            {},
        )
        c.frames(100, 0)
        return game

    def pos():
        return (*g.location(), *g.position())

    def check(expected):
        assert g.unlocked() and g.surfing() and pos() == expected, (
            pos(),
            expected,
            g.unlocked(),
            g.surfing(),
        )
        assert c.read8(0x0200159B) & 15 == 1
        layout = c.read32(0x02001AA0)
        assert layout == {A: 0x092DF210, B: 0x094CBACC}[expected[:2]], hex(layout)
        assert cell(*expected[2:]) == 0x1170

    def cell(x, y):
        return (
            c.read16(
                c.read32(0x03002618) + 2 * ((y + 7) * c.read32(0x03002610) + x + 7)
            )
            & 0xFFFF
        )

    def photo(name):
        path = folder / (name + ".png")
        Image.frombytes(
            "RGBA", (240, 160), ctypes.string_at(c.image(), 240 * 160 * 4)
        ).convert("RGB").save(path)
        record["views"][name] = [pos(), digest(path)]

    def save(name):
        place = pos()
        path = folder / (name + ".sav")
        g.save_continue(path)
        c.frames(100, 0)
        check(place)
        record["saves"][name] = [place, digest(path)]
        photo(name)

    def wait():
        # A chamada de telefone da campanha pode ocorrer durante o trajeto.
        for _ in range(24):
            if g.unlocked():
                return
            g.press(1, 2, 60)
        raise AssertionError(("controle não devolvido", pos()))

    def step(d, wall=False):
        src = pos()
        key, dx, dy = DIR[d]
        x, y = src[2] + dx, src[3] + dy
        seam = (src[:2] == A and x < 0) or (src[:2] == B and x == 32)
        target = (*src[:2], x, y)
        if seam:
            target = (*B, 31, y - 27) if x < 0 else (*A, 0, y + 27)
            label = f"{d}{y if x < 0 else y + 27}"
            photo(label + "-antes")
        word = cell(x, y)
        assert word & 0xC00 if wall else word == 0x1170, (src, d, hex(word))
        if wall:
            target = src
        for attempt in range(3):
            g.press(key, 7, 0)
            remaining = 85
            if seam:
                # O cabeçalho troca antes das coordenadas e da rolagem.
                # A primeira tentativa pode também só virar o personagem.
                while remaining > 7 and pos() != target:
                    c.frames(1, 0)
                    remaining -= 1
                if pos() == target:
                    record["crossings"][label] = 92 - remaining
                    c.frames(7, 0)
                    remaining -= 7
                    photo(label + "-durante")
            c.frames(remaining, 0)
            wait()
            if pos() != src:
                break
        check(target)
        if seam:
            photo(label + "-depois")
        record["steps"].append([src, d, target, word, attempt + 1])

    try:
        if oeste:
            # Partir do mar sem gravar posições. Em x=22, a janela de SAVE
            # termina antes do recife. O #307 carrega sua própria borda.
            g = load(after, seed)
            check((*B, 31, 20))
            for _ in range(9):
                step("L")
            save("fora")
            c.stop()
            g = load(before, folder / "fora.sav")
            check((*B, 22, 20))
            for _ in range(8):
                step("R")
            step("R", True)
            save("oeste")
            c.stop()
            g = load(after, folder / "oeste.sav")
            check((*B, 30, 20))
            photo("aberto")
            step("R")
            step("R")
            check((*A, 0, 47))
            step("L")
            step("L")
            check((*B, 30, 20))
            save("retorno")
            (folder / "campo.json").write_text(
                json.dumps(record, separators=(",", ":")) + "\n"
            )
            return

        g = load(before, seed)
        check((*A, 2, 47))
        step("L", True)
        photo("antes")
        save("antigo")
        c.stop()
        g = load(after, folder / "antigo.sav")
        check((*A, 2, 47))
        photo("aberto")
        step("L")
        step("L")
        save("rota104")
        for _ in range(15):
            step("L")
        check((*B, 17, 20))
        photo("braco")
        for _ in range(14):
            step("R")
        save("petalburg")
        step("R")
        for y in (45, 46, 48, 49):
            while pos()[3] != y:
                step("U" if y < pos()[3] else "D")
            if y in (45, 49):
                step("U" if y == 45 else "D", True)
            step("L")
            if y in (45, 49):
                step("U" if y == 45 else "D", True)
            step("R")
            step("R")
            step("R")
            step("L")
            step("L")
        step("U")
        step("U")
        step("R")
        step("R")
        check((*A, 2, 47))
        save("retorno")
        (folder / "campo.json").write_text(
            json.dumps(record, separators=(",", ":")) + "\n"
        )
        print(ed, len(record["steps"]), pos(), flush=True)
    finally:
        c.stop()


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:5]), sys.argv[5])
    run(*map(Path, sys.argv[1:5]), sys.argv[5], oeste=True)
