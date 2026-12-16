"""Atalhos de Granite Cave. A volta longa passa pela câmara 98.11. A curta exige bicicleta."""

import ctypes
import json
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from travessia import keypress
from triagem import ROMS
from voltas import MANIFEST, MOVES, SEED, Run, capture, place_outside

# A letra final de cada segmento aciona uma escada.
LONG = [
    ("L", [24, 8, 4, 21]),
    ("ONNNNNNLLLNNLLLLLLLLLLLLLLLLSSSLLSLSSSLLLS", [24, 9, 28, 21]),
    ("OONONNOOOOOOOOOOOOOOOOOSSOOOONN", [98, 11, 10, 3]),
    ("N", [24, 9, 4, 18]),
    ("LLNNLLLLLNLLLLLLLLLLNLLLLLLLLN", [24, 8, 29, 13]),
    ("OOOO", [24, 7, 35, 3]),
]
SOUTH = "O" * 23 + "SOOOSSSSSLLLS"
BIKE = "O" * 7 + "N" * 3 + "L" * 11


def register(c):
    # Na compilação do #256, a quinta bolsa guarda os itens-chave.
    # Usar uma vaga e preservar a chave da quantidade cifrada.
    base = c.read32(0x030052CC)
    pocket = 0x02006B94
    first = c.read32(pocket)
    assert first == base + 0xF10 and c.read16(pocket + 4) & 1023 == 96
    assert c.read16(base + 0x496) == 0
    blank = next(first + 4 * i for i in range(96) if c.read16(first + 4 * i) == 0)
    c.write16(blank, 707)
    c.write16(blank + 2, c.read16(blank + 2) ^ 1)
    c.write16(base + 0x496, 707)


def pos(g):
    return [
        *g.location(),
        *g.position(),
        g.c.read8(0x0200159B) & 15,
        g.c.read8(0x02001560) & 15,
    ]


def test(g, x, y, folder, cycling):
    level = 9 if cycling else 7
    tag = f"24-{level}_{x}-{y}"
    log = []

    def snap(label):
        capture(g.c).save(folder / f"{tag}-{label}.png")

    def walk(keys, door=None, jump=False):
        for index, k in enumerate(keys):
            prev = pos(g)
            dx, dy, key = MOVES[k]
            change = door is not None and index == len(keys) - 1
            length = 2 if jump else 1
            expected = (
                door
                if change
                else prev[:2] + [prev[2] + dx * length, prev[3] + dy * length]
            )
            keypress(g, key, 300 if change else 42 if jump else 0)
            current = pos(g)
            assert (
                current[:4] == expected and g.unlocked() and current[-1] == prev[-1]
            ), (
                tag,
                k,
                prev,
                expected,
                current,
            )
            log.append([k, *current])

    g.c.write16(g.c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 250)
    if cycling:
        register(g.c)
    direct = "S" if cycling and y == 5 else "O" if cycling else "L"
    u, v, _ = MOVES[direct]
    place_outside(g, (24, level), x - u, y - v)
    start = pos(g)
    snap("origem")
    walk(direct, jump=True)
    landing = pos(g)
    assert landing[:4] == [24, level, x + u, y + v]
    snap("pouso")
    battery = g.save_continue(folder / f"{tag}.sav")
    assert pos(g) == landing
    snap("continue")
    g.press({"L": 32, "O": 16, "S": 64}[direct], hold=12, wait=42)
    assert g.unlocked() and pos(g) == landing
    if cycling:
        walk({3: "OSS", 4: "OS", 5: "OOON"}[y], [24, 8, 8, 5])
        g.press(4, hold=2, wait=100)
        assert pos(g)[-1] == 2
        snap("bicicleta")
        for k in BIKE:
            before = pos(g)
            dx, dy, key = MOVES[k]
            for _ in range(32):
                g.c.frames(1, key)
                if pos(g)[2:4] != before[2:4]:
                    break
            current = pos(g)
            assert (
                current[:4] == [24, 8, before[2] + dx, before[3] + dy]
                and current[-1] == 2
            )
            log.append([k, *current])
            if current[2:4] == [5, 2]:
                snap("piso")
        walk("S", [24, 9, 12, 3])
        g.press(4, hold=2, wait=100)
        assert pos(g)[-1] == 1
        walk("O" + ("S" if y != 3 else ""))
    else:
        if x == 13:
            walk("L", jump=True)
        walk({10: "S", 11: "", 12: "N"}[y])
        for j, (keys, door) in enumerate(LONG):
            walk(keys, door)
            snap(f"porta-{j}")
        walk(SOUTH + "S" * (y - 10))
        if x == 15:
            walk("L", jump=True)
    assert pos(g) == start and g.var(0x4021) > 0
    snap("volta")
    return {"origem": start, "pouso": landing, "bateria": battery, "passos": log}


def play(ed, lib, output):
    core = ctypes.CDLL(lib)
    core.image.restype = ctypes.c_void_p
    dest = Path(output) / ed / "granito"
    dest.mkdir(parents=True, exist_ok=True)
    rom = (ROMS / f"Pokemon-Journey-Gen1-4-{ed}.gba").resolve()
    seed = SEED / f"{ed.lower()}-24-insignias.sav"
    sha = sha256(rom.read_bytes()).hexdigest()
    assert sha == json.loads(MANIFEST.read_bytes())[ed]["rom_sha256"]
    rec = {
        "edicao": ed,
        "rom": sha,
        "semente": sha256(seed.read_bytes()).hexdigest(),
        "voltas": {},
    }
    with TemporaryDirectory() as td:
        pairs = [(10, 3), (10, 4), (11, 5)] + [
            (x, y) for x in (13, 15) for y in (10, 11, 12)
        ]
        for x, y in pairs:
            g = Run(core, rom, seed, Path(td), 0x081A7A31)
            tag = f"24-{9 if y <= 5 else 7}_{x}-{y}"
            try:
                rec["voltas"][tag] = test(g, x, y, dest, y <= 5)
                print(ed, tag, len(rec["voltas"][tag]["passos"]), flush=True)
            except Exception:
                capture(core).save(dest / "erro.png")
                raise
            finally:
                core.stop()
        (dest / "percurso.json").write_text(json.dumps(rec, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use sem -O")
    play(*sys.argv[1:])
