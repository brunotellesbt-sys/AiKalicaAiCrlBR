"""Teste de colisão, encontro com o nadador e retomada do save no mGBA."""

from hashlib import sha256
from pathlib import Path
from runpy import run_path
from zipfile import ZipFile, ZIP_DEFLATED
from PIL import Image
import ctypes, json, sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sea = run_path(str(HERE.parent / "gen1-4-sea31/provar.py"))
KEY = (90, 66)


def run(lib, base, current, out, ed):
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder = out / ed
    folder.mkdir(parents=True, exist_ok=True)
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    old, new = base / name, current / name
    seed = folder / "inicio.sav"
    with ZipFile(HERE.parent / f"gen1-4-sea31/provas/{ed}.zip") as z:
        seed.write_bytes(z.read("canal.sav"))
    report = dict(
        rom=sha256(new.read_bytes()).hexdigest(),
        origem=sha256(old.read_bytes()).hexdigest(),
        saves={},
        atores={},
        percurso=[],
    )

    def boot(rom, save):
        g = sea["SeaRun"](c, rom, save, folder, sea["field"]["FIELD"])
        g.output, g.inputs, g.steps, g.meta = folder, [], [], {}
        g.fast_text()
        c.frames(80, 0)
        assert g.location() == KEY and g.surfing() and g.unlocked()
        return g

    def photo(stem):
        Image.frombytes("RGBA", (240, 160), ctypes.string_at(c.image(), 240 * 160 * 4)).convert(
            "RGB"
        ).save(folder / (stem + ".png"))

    def save(stem):
        path = folder / (stem + ".sav")
        before = g.position()
        report["saves"][stem] = g.save_continue(path)
        assert g.position() == before and g.surfing() and g.unlocked()
        return path

    def check(stem, expected):
        actors = []
        for p in range(0x02001590, 0x02001590 + 16 * 36, 36):
            if c.read8(p) & 1 and (c.read8(p + 10), c.read8(p + 9), c.read8(p + 8)) == (*KEY, 1):
                actors.append((c.read16(p + 16) - 7, c.read16(p + 18) - 7))
        assert actors == [expected] and g.position() != expected, (actors, expected, g.position())
        report["atores"][stem] = [g.position(), expected]

    def step(key, target, encounter=False):
        prev = g.position()
        for _ in range(2):
            g.press(sea["field"]["DIR"][key][0], 7, 44)
            if not encounter and not g.unlocked():
                g.resume_walk()
            if g.position() != prev:
                break
        assert g.location() == KEY and g.position() == target and g.surfing(), (
            key,
            prev,
            g.position(),
            target,
        )
        report["percurso"].append(target)

    def battle():
        c.frames(195, 0)
        check("aproximacao", (4, 10))
        for _ in range(28):
            g.press(1, 2, 80)
            if c.read32(0x030067D8) == 0x080853FD:
                break
        assert c.read32(0x030067D8) == 0x080853FD
        c.frames(370, 0)
        trainer = c.read16(0x0200081A)
        assert c.read32(0x020000C8) & 8 and trainer == 0x5E8, trainer
        report["treinador"] = trainer
        photo("batalha")

    print(ed, "save do #300", flush=True)
    g = boot(old, seed)
    g.warp(KEY, 5, 11)
    c.frames(80, 0)
    check("antes", (10, 9))
    step("R", (5, 11))
    photo("antes")
    legacy = save("antigo")
    c.stop()
    g = boot(new, legacy)
    assert g.position() == (5, 11)
    check("continue", (4, 9))
    photo("continue")
    # Cruzar a antiga divisória, salvar sobre uma das pedras retiradas
    # e voltar ao ponto da foto depois de percorrer as sete casas.
    step("R", (6, 11))
    save("abertura")
    for x in range(7, 11):
        step("R", (x, 11))
    for x in range(9, 5, -1):
        step("L", (x, 11))
    step("U", (6, 10))
    step("U", (6, 10))
    for y in range(11, 17):
        step("D", (6, y))
    for y in range(15, 10, -1):
        step("U", (6, y))
    step("L", (5, 11))
    check("volta", (4, 9))
    step("L", (4, 11), True)
    battle()
    c.stop()

    print(ed, "jogador no destino", flush=True)
    g = boot(old, seed)
    g.warp(KEY, 5, 9)
    c.frames(80, 0)
    overlap = save("ocupado")
    c.stop()
    g = boot(new, overlap)
    assert g.position() == (5, 9)
    check("ocupado", (4, 9))
    c.stop()

    print(ed, "canal nos dois sentidos", flush=True)
    g = boot(new, seed)
    assert g.position() == (3, 10)
    for y in range(9, -1, -1):
        step("U", (3, y))
    # Voltar pela divisa para conferir a posição do evento em uma entrada nova.
    g.press(64, 7, 90)
    assert g.location() == (37, 49) and g.position() == (13, 26)
    step("D", (3, 0))
    for y in range(1, 21):
        step("D", (3, y))
        if y == 9:
            check("entrada", (5, 9))
    for y in range(19, 9, -1):
        step("U", (3, y))
    check("retorno", (5, 9))
    c.stop()
    (folder / "campo.json").write_text(json.dumps(report, indent=2) + "\n")
    with ZipFile(out / (ed + ".zip"), "w", ZIP_DEFLATED, compresslevel=9) as z:
        for file in [
            "antes.png",
            "continue.png",
            "batalha.png",
            "campo.json",
            *(s + ".sav" for s in report["saves"]),
        ]:
            z.write(folder / file, file)


if __name__ == "__main__":
    run(*(Path(s).resolve() for s in sys.argv[1:5]), sys.argv[5])
