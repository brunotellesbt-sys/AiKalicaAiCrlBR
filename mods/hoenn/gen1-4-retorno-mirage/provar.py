"""Exercise both exits of Route 90 and Rodney’s actual battle in mGBA."""
import ctypes
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys
from zipfile import ZipFile
from types import SimpleNamespace

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sea = run_path(str(HERE.parent / "gen1-4-ever-grande/provar.py"))
POINTS = {
    "retorno": (94, 25, 0, 16),
    "curva": (94, 25, 1, 20),
    "129": (0, 44, 78, 35),
}
sys.path[:0] = [str(HERE.parent / folder) for folder in
                ("gen1-4-dewford-ivs", "gen1-4-dewford-training")]
from test_services import Services


def heap_free(c):
    """Ler a lista circular de blocos do jogo, sem mudar os tamanhos."""
    first = address = c.read32(0x03001574)
    seen, free = set(), []
    while address not in seen:
        assert 0x0201960C <= address < 0x02035B0C
        assert c.read16(address + 2) == 0xA3A3, hex(address)
        seen.add(address)
        if not c.read8(address) & 1:
            free.append(c.read32(address + 4) & 0x3FFFF)
        address = c.read32(address + 12)
    assert address == first and free
    return {"bytes": sum(free), "largest": max(free)}


def check_zoom(g, c, cycles, photo):
    from validate_atlas_approved_routes import capture_atlas

    symbols = sea["SYM"]
    state = symbols["sJourneyWorldMap"]
    samples = []
    start = g.location(), g.position()

    def check_screen(name):
        assert c.read32(state) == 0x0203BF00
        if name == "atlas-2x":
            assert c.read32(0x0203BF00 + 0x814) == 0x0203C800
        if not samples:
            photo(name)

    for _ in range(cycles):
        capture_atlas(dict(lib=c, s=symbols, press=lambda k: g.press(k, 2, 40),
                           step=lambda n: c.frames(n, 0), picture=check_screen))
        g.press(2, 2, 200)
        g.press(2, 2, 90)
        assert not c.read32(state) and g.surfing() and g.unlocked()
        assert (g.location(), g.position()) == start
        samples.append(heap_free(c))
    if samples[-1]["bytes"] < samples[0]["bytes"]:
        raise AssertionError(samples)
    return samples


def run(lib, src, out, ed, tag, cycles=0):
    c = ctypes.CDLL(str(Path(lib).resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder = Path(out) / ed / tag
    folder.mkdir(exist_ok=True, parents=True)
    seed = folder / "inicio.sav"
    with ZipFile(ROOT / f"Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{ed}.zip") as z:
        seed.write_bytes(z.read("A/lilycove.sav"))
    rom = Path(src) / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    log = {"sha256": sha256(rom.read_bytes()).hexdigest()}
    g = sea["SeaRun"](c, rom, seed, folder, sea["field"]["FIELD"])
    g.output, g.inputs, g.steps, g.meta = folder, [], [], {}
    g.fast_text()

    def state():
        return (*g.location(), *g.position())

    def place(group, number, x, y):
        g.warp((group, number), x, y)
        c.frames(180, 0)
        assert state() == (group, number, x, y) and g.unlocked(), state()
        c.write16(c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 500)

    def photo(name):
        pixels = ctypes.string_at(c.image(), 240 * 160 * 4)
        Image.frombytes("RGBA", (240, 160), pixels).convert("RGB").save(folder / f"{name}.png")
        log[name] = state()

    def move(direction, target=None, blocked=False):
        key, dx, dy = sea["field"]["DIR"][direction]
        pt = state()
        dest = pt if blocked else target or (*pt[:2], pt[2] + dx, pt[3] + dy)
        for _ in range(2):
            g.press(key, 8, 210 if target else 48)
            if not g.unlocked():
                c.frames(100, 0)
                if not g.unlocked():
                    g.resume_walk()  # Chamada do Rotom durante a travessia.
            if state() != pt:
                break
        if state() != dest or not g.unlocked():
            photo("erro")
            raise AssertionError((pt, direction, state(), dest))
        log.setdefault("steps", []).append([pt, direction, state()])

    def path(directions):
        for d in directions:
            move(d)

    def wall(d):
        move(d, blocked=True)

    for name, pt in POINTS.items():
        place(*pt)
        assert g.surfing()
        photo(name)

    if tag == "antes":
        place(94, 52, 0, 1)
        move("R", POINTS["retorno"])
        wall("L")
        photo("bloqueio")
    else:
        # Seis faixas de ida e volta pela conexão superior.
        place(94, 25, 0, 7)
        for y in range(7, 13):
            move("L", (0, 44, 79, y + 24))
            move("R", (94, 25, 0, y))
            assert g.surfing()
            if y < 12:
                move("D")
        # Da 129 até o braço das cavernas, sem outro teleporte.
        move("L", (0, 44, 79, 36))
        move("R", (94, 25, 0, 12))
        path("RDDDDL")
        assert state() == POINTS["retorno"]
        for y in range(16, 22):
            move("L", (94, 52, 0, y - 15))
            move("L", (94, 27, 27, y - 5))
            move("R", (94, 52, 0, y - 15))
            move("R", (94, 25, 0, y))
            assert g.surfing()
            if y < 21:
                move("D")
        wall("D")
        path("UUUUU")
        log["save"] = g.save_continue(folder / "retorno.sav")
        assert state() == POINTS["retorno"]
        move("L", (94, 52, 0, 1))
        move("R", POINTS["retorno"])
        photo("continue")

    # Preparar o time e deixar Rodney abordar o jogador durante o Surf.
    place(0, 45, 70, 25)
    for i in range(0, 600, 4):
        c.write32(0x020365CC + i, 0)
    c.write8(0x020365C4, 0)
    Services.native(SimpleNamespace(c=c, run=g), 0x0820EAA0, 258, 9, 0)
    assert c.read8(0x020365C4) == 1 and c.read8(0x020365CC + 84) == 9
    flag = c.read32(0x030052CC) + 0x1E30 + (0x500 + 165) // 8
    c.write8(flag, c.read8(flag) & ~(1 << 5))
    photo("aproximacao")
    for _ in range(5):
        g.press(64, 8, 40)
        if not g.unlocked():
            break
    assert not g.unlocked() and state() == (0, 45, 70, 21), state()
    photo("abordagem")
    for i in range(500):
        # Manter o primeiro menu na tela e escolher Water Gun.
        button = 16 if i == 62 else 1 if i < 37 or i > 60 else 2
        g.press(button, 2, 18)
        if i == 30:
            photo("rodney")
        if i == 58:
            photo("batalha")
            assert c.read16(0x020003D4) == 258 and c.read16(0x020003D4 + 140) == 129
            slide = c.read32(c.read32(0x020000D0) + 0x334)
            log["message_pointer"] = hex(slide)
            log["controller"] = hex(c.read32(0x030024FC))
            if tag == "antes":
                assert slide == 0x1000, log
            else:
                assert not slide and c.read32(0x030024FC) == 0x0805ED8D, log
        if tag == "antes" and i == 95:
            assert c.read32(0x02000144) == 0x08291B0D
            break
        if i > 60 and g.unlocked():
            assert tag == "depois" and c.read8(flag) & (1 << 5)
            c.frames(90, 0)
            assert state() == (0, 45, 70, 21) and g.surfing()
            log["battle_frames"] = (i + 1) * 20
            move("L")
            assert g.surfing()
            photo("vitoria")
            break
    else:
        photo("erro")
        raise AssertionError("Rodney não liberou o jogador")
    if int(cycles) > 0 and tag == "depois":
        log["zoom"] = check_zoom(g, c, int(cycles), photo)
        path("RL")
        assert g.surfing()
        photo("retorno-zoom")
    c.stop()
    (folder / "run.json").write_text(json.dumps(log, indent=2) + "\n")


if __name__ == "__main__":
    run(*sys.argv[1:])
