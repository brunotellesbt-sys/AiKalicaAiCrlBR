"""Percursos pelo controle, saves de bateria e capturas no mGBA."""

import ctypes
import json
import sys
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image

HERE = Path(__file__).resolve().parent
title = HERE.parent / "gen1-4-fire-emerald"
sys.path.insert(0, str(title))
FireRun = run_path(str(title / "provar.py"))["FireRun"]
PATH, SEA, ISLAND, PYRE = (37, 56), (95, 95), (0, 45), (0, 37)
R, L, U, D = 16, 32, 64, 128
FIELD = 0x081A7A31


def run(lib, base, updated, out, ed):
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder = out / ed
    folder.mkdir(exist_ok=True, parents=True)
    seed = folder / "origem.sav"
    if not seed.exists():
        with ZipFile(HERE / f"provas/{ed}.zip") as z:
            seed.write_bytes(z.read(seed.name))
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    old, new = base / name, updated / name
    report = {
        "rom": sha256(new.read_bytes()).hexdigest(),
        "base": sha256(old.read_bytes()).hexdigest(),
        "passos": [],
        "atlas": {},
        "saves": {},
        "buffers": [],
        "cameras": [],
    }

    def photo(tag):
        Image.frombytes(
            "RGBA", (240, 160), ctypes.string_at(c.image(), 240 * 160 * 4)
        ).convert("RGB").save(folder / (tag + ".png"))

    def state():
        return (*g.location(), *g.position(), bool(c.read8(0x02001560) & 8))

    def check(k, x, y, surf=True):
        assert g.unlocked() and state() == (*k, x, y, surf), (state(), k, x, y, surf)
        if k == ISLAND:
            assert c.read16(c.read32(0x030052CC) + 0x32) == 263

    def repel():
        c.write16(c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 500)

    def boot(rom, slot):
        return FireRun(c, rom, slot, folder, FIELD)

    def prepare(k, x, y, surf=True):
        g.warp(k, x, y)
        c.frames(90, 0)
        repel()
        check(k, x, y, surf)

    def camera():
        # Mesma janela física antes e depois da divisa. Ler a grade ativa
        # para detectar um recife antigo no vizinho mesmo com o mapa correto.
        stride = c.read32(0x03002610)
        ptr = c.read32(0x03002618)
        x0, y0 = (52, 40) if g.location() == PATH else (-4, 9)
        for j in range(7):
            for i in range(11):
                at = (y0 + j + 7) * stride + x0 + i + 7
                actual = c.read16(ptr + 2 * at) & 0xFFFF
                target = 0x1643 if j in (0, 6) and i <= 4 else 0x112B
                assert actual == target, (state(), i, j, actual, target)
        report["cameras"].append(state())

    def step(key, k, x, y, surf=True):
        before = state()
        if before[:2] != k:
            camera()
        for _ in range(2):
            g.press(key, 7, 44)
            if not g.unlocked():
                g.resume_walk()
            if state() != before:
                break
        check(k, x, y, surf)
        report["passos"].append(state())
        if before[:2] != k:
            camera()
            buffers = c.read16(0x02035B3C)
            assert buffers == 0
            report["buffers"].append(buffers)

    def save(tag):
        path = folder / (tag + ".sav")
        before = state()
        digest = g.save_continue(path)
        assert g.unlocked() and state() == before
        report["saves"][tag] = {"sha256": digest, "posicao": before}
        return path

    def pin(tag, expected):
        g.press(8, 2, 125)
        actions = [c.read8(0x0203AEA0 + i) for i in range(c.read8(0x0203AEAE))]
        (idx,) = [
            i
            for i, act in enumerate(actions)
            if c.read32(0x09091950 + act * 8 + 4) & ~1 == 0x0821E0E8
        ]
        for _ in actions:
            if c.read8(0x0203AE9C) == idx:
                break
            g.press(D, 2, 40)
        g.press(1, 2, 145)
        ptr = c.read32(0x02009A78)
        pos = tuple(c.read8(ptr + i) & 255 for i in (2060, 2061))
        cursor = tuple(c.read8(ptr + i) & 255 for i in (2056, 2057))
        assert pos == cursor == expected, (tag, pos, cursor, expected)
        report["atlas"][tag] = [state(), pos, c.read16(ptr + 2054)]
        photo(tag + "-1x")
        g.press(256, 2, 89)
        photo(tag + "-2x")
        g.press(2, 2, 200)
        g.press(2, 2, 90)
        assert g.unlocked()

    # Baterias feitas no par anterior, na boca fechada e sobre a futura ilha.
    g = boot(old, seed)
    check(PATH, 23, 43)
    photo("origem")
    prepare(SEA, 1, 12)
    photo("recife")
    gate = save("recife")
    prepare(ISLAND, 42, 5)
    photo("mar-antigo")
    sea = save("mar-antigo")
    c.stop()
    g = boot(new, gate)
    check(SEA, 1, 12)
    photo("abertura")
    step(L, SEA, 0, 12)
    step(L, PATH, 55, 43)
    c.stop()
    g = boot(new, seed)
    check(PATH, 23, 43)
    repel()
    pin("water-path", (198, 97))
    for x in range(24, 56):
        step(R, PATH, x, 43)
        if x in (25, 39, 55):
            photo("canal-" + str(x))
            pin("gps-" + str(x), (199 + (x - 24) // 8, 97))
        if x == 39:
            save("canal")
    step(R, SEA, 0, 12)
    step(R, SEA, 1, 12)
    photo("rota-72")
    pin("mar", (203, 97))
    save("rota-72")
    for x in range(2, 5):
        step(R, SEA, x, 12)
    for y in (11, 10):
        step(U, SEA, 4, y)
    for y in (11, 12):
        step(D, SEA, 4, y)
    for x in range(3, -1, -1):
        step(L, SEA, x, 12)
    for x in range(55, 22, -1):
        step(L, PATH, x, 43)
    photo("retorno")
    # Todas as cinco faixas livres, nos dois sentidos, sem nova carga entre elas.
    prepare(PATH, 54, 41)
    for y in range(41, 46):
        if y > 41:
            step(D, PATH, 54, y)
        step(R, PATH, 55, y)
        step(R, SEA, 0, y - 31)
        step(R, SEA, 1, y - 31)
        photo(f"faixa-{y}")
        step(L, SEA, 0, y - 31)
        step(L, PATH, 55, y)
        step(L, PATH, 54, y)
    print(ed, "canal", len(report["buffers"]), flush=True)

    # Surfar pelos dois lados do Monte Pira, sem deixar a Rota 122.
    for x, tag, point in ((4, "oeste", 87), (34, "leste", 92)):
        prepare(PYRE, x, 6)
        for y in range(7, 35):
            step(D, PYRE, x, y)
            if y == 18:
                photo(tag)
                pin(tag, (point, 81))
                save(tag)
        for y in range(33, 5, -1):
            step(U, PYRE, x, y)
    c.stop()
    print(ed, "Rota 122", flush=True)

    # O mesmo save em que não havia ilha deve permitir desembarque imediato.
    g = boot(new, sea)
    check(ISLAND, 41, 31)
    repel()
    photo("praia")
    for y in range(30, 13, -1):
        step(U, ISLAND, 41, y, y == 30)
        if y in (29, 22, 14):
            photo("ilha-" + str(y))
    step(L, ISLAND, 40, 14, False)
    step(U, ISLAND, 40, 13, False)
    step(L, ISLAND, 39, 13, False)
    for y in range(12, 6, -1):
        step(U, ISLAND, 39, y, False)
    save("mirage")
    check(ISLAND, 39, 7, False)
    photo("grama")
    pin("mirage", (117, 96))
    for y in range(8, 14):
        step(D, ISLAND, 39, y, False)
    step(R, ISLAND, 40, 13, False)
    step(D, ISLAND, 40, 14, False)
    step(R, ISLAND, 41, 14, False)
    for y in range(15, 30):
        step(D, ISLAND, 41, y, False)
    photo("areia")
    # Voltar pelo comando normal de Surf na praia.
    g.press(1, 2, 75)
    for _ in range(18):
        if g.unlocked() and state()[-1]:
            break
        g.press(1, 2, 55)
    # A animação de Surf começa antes de o avatar mudar de casa.
    c.frames(150, 0)
    photo("reembarque")
    check(ISLAND, 41, 30)
    step(D, ISLAND, 41, 31)
    save("mar")
    for x, y in ((20, 19), (60, 27), (46, 0), (32, 31)):
        prepare(ISLAND, x, y)
        photo(f"margem-{x}-{y}")
    c.stop()
    print(ed, "Mirage Island", flush=True)
    (folder / "campo.json").write_text(json.dumps(report, indent=2) + "\n")
    with ZipFile(out / (ed + ".zip"), "w", compression=ZIP_DEFLATED) as z:
        for f in sorted(folder.iterdir()):
            if f.name != "loaded.sav":
                z.write(f, f.name)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:5]), sys.argv[5])
