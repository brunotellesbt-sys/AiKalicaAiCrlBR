"""Percursos de volta com gravação de menu após o salto. Executar da raiz."""

import ctypes
import json
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from triagem import OUT, ROMS, D, rows

sys.path.insert(0, str(OUT.parent / "mapas"))
from portas import Cart, Run, place_outside
from validar import capture

MOVES = {
    key[0].upper(): (dx, dy, btn) for (key, dx, dy), btn in zip(D, [16, 32, 64, 128])
}
SEED = Path("Aqui/provas-ia2-gen1-4/24-insignias")
MANIFEST = Path("mods/hoenn/gen1-4-lavender-norte/manifest.json")


def prepare(g):
    # Apenas a cópia de ensaio. A partida já tem Surf. Marcar os treinadores
    # de Victory Road vencidos para isolar o caminho, sem retirar objetos.
    origin = g.c.read32(0x030052CC)
    for i in (79, 96, 80, 325, 324, 81, 97, 98, 540, 546, 82, 83, 99, 100, 417, 38):
        flag = 0x500 + i
        p = origin + 0x1E30 + flag // 8
        g.c.write8(p, g.c.read8(p) | (1 << (flag % 8)))
    g.c.write16(origin + 0x2198 + 2 * 0x21, 250)
    assert g.var(0x4021) == 250


def act(g, key):
    g.press(key, hold=3, wait=28)
    for _ in range(16):
        g.press(1, hold=2, wait=65)
        if g.unlocked():
            break
    g.c.frames(145, 0)
    assert g.unlocked()


def step(g, key, expected):
    initial = g.position()
    for _ in range(2):
        for _ in range(6):
            g.c.frames(4, key)
            if g.position() != initial:
                break
        g.c.frames(28, 0)
        if not g.unlocked():
            g.resume_walk()
        if g.position() != initial:
            break
    assert g.position() == expected, (initial, key, g.position(), expected)


def travel(g, cart, row, out):
    group, num, x, y = [int(row[k]) for k in ("grupo", "numero", "x", "y")]
    tag = f"{group}-{num}_{x}-{y}"
    room = (group, num)
    w, _h, grid, _ = cart.room(room)

    def tile(xy):
        i = grid + 2 * (xy[1] * w + xy[0])
        return int.from_bytes(cart.data[i : i + 2], "little")

    def observe(xy):
        assert g.position() == xy and g.location() == room and g.unlocked(), (
            xy,
            g.position(),
            g.location(),
        )
        z = g.c.read8(0x0200159B) & 15
        mode = g.c.read8(0x02001560) & 9
        assert mode in (1, 8)
        return [*xy, z, mode]

    def shot(label):
        capture(g.c).save(out / (tag + "-" + label + ".png"))

    dx, dy, key = MOVES[row["sentido"][0].upper()]
    origin = x - dx, y - dy
    landing = x + dx, y + dy
    prepare(g)
    # O objeto 5 ocupa (40,26) até recolher o item pelo botão A.
    if room == (24, 43) and origin == (40, 26) and not g.flag(0x43C):
        place_outside(g, room, 39, 26)
        act(g, 16)
        assert g.flag(0x43C)
        step(g, 16, origin)
    else:
        place_outside(g, room, *origin)
    g.c.frames(45, 0)
    record = {
        "mapa": row["mapa"],
        "ponto": tag,
        "origem": observe(origin),
        "volta": row["caminho"],
    }
    shot("origem")
    g.press(key, hold=12, wait=58)
    record["pouso"] = observe(landing)
    shot("pouso")
    record["bateria"] = g.save_continue(out / f"{tag}.sav")
    assert observe(landing) == record["pouso"]
    shot("continue")
    g.press({16: 32, 32: 16, 64: 128, 128: 64}[key], hold=12, wait=42)
    assert observe(landing) == record["pouso"]
    record["inverso_bloqueado"] = True
    path = []
    levels = set()
    for i, direction in enumerate(record["volta"]):
        u, v, button = MOVES[direction]
        a, b = g.position()
        nxt = a + u, b + v
        lev = tile(nxt) >> 12
        if lev == 1 and not (g.c.read8(0x02001560) & 8):
            assert room == (24, 45) and (a, b) == (34, 17)
            act(g, button)
            shot("surf")
        else:
            step(g, button, nxt)
        state = observe(nxt)
        if lev == 15 and state[2] not in levels:
            shot("ponte-" + str(state[2]))
            levels.add(state[2])
        assert (state[3] == 8) == (lev == 1), state
        path.append(state)
    assert path[-1] == record["origem"], (tag, path[-1], record["origem"])
    record["observado"] = path
    shot("volta")
    return record


def play(ed, lib, output, *tags):
    if not __debug__:
        raise SystemExit("Use sem -O")
    core = ctypes.CDLL(lib)
    core.image.restype = ctypes.c_void_p
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    rom = (ROMS / name).resolve()
    seed = SEED / f"{ed.lower()}-24-insignias.sav"
    cart = Cart(rom.read_bytes())
    sha = sha256(cart.data).hexdigest()
    assert sha == json.loads(MANIFEST.read_bytes())[ed]["rom_sha256"]
    dest = Path(output) / ed
    dest.mkdir(parents=True, exist_ok=True)
    tests = [r for r in rows(OUT / "saltos.tsv") if r["id_ia4"] and r["caminho"]]
    assert len(tests) == 33
    with TemporaryDirectory() as td:
        for row in tests:
            tag = f"{row['grupo']}-{row['numero']}_{row['x']}-{row['y']}"
            if tags and tag not in tags:
                continue
            try:
                g = Run(core, rom, seed, Path(td), 0x081A7A31)
                record = travel(g, cart, row, dest)
                record.update(
                    rom=sha, edicao=ed, semente=sha256(seed.read_bytes()).hexdigest()
                )
                (dest / f"{tag}.json").write_text(
                    json.dumps(record, ensure_ascii=False) + "\n"
                )
                print(ed, tag, len(record["observado"]), "OK", flush=True)
            except Exception:
                capture(core).save(dest / (tag + "-erro.png"))
                raise
            finally:
                core.stop()


if __name__ == "__main__":
    play(*sys.argv[1:])
