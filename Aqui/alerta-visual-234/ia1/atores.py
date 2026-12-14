"""Caso 13 · lê cada consumidor em OAM e VRAM e testa a aproximação no mGBA."""
import argparse
import ctypes
from runpy import run_path
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory


from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-npc-117"
sys.path[:0] = [str(PACK), str(HERE.parent)]
from quadros import START, END, GFX, sha
from capturar import Regional, FIELD, UP, LEFT, RIGHT

place = run_path(str(ROOT / "Aqui/provas-gen1-4/ia4/campo.py"))["place_outside"]


def ptr(data, p):
    return struct.unpack_from("<I", data, p)[0] - 0x8000000


def inventory(raw):
    result = {}
    table = 0x1516C90
    starts = [ptr(raw, table + i * 4) for i in range(100)] + [table]
    assert starts == sorted(starts)
    for g, (first, end) in enumerate(zip(starts, starts[1:])):
        for n in range((end - first) // 4):
            header = ptr(raw, first + n * 4)
            events = ptr(raw, header + 4)
            if events < 0:
                continue
            for k in range(raw[events]):
                p = ptr(raw, events + 4) + 24 * k
                if struct.unpack_from("<H", raw, p + 1)[0] != GFX:
                    continue
                x, y = struct.unpack_from("<hh", raw, p + 4)
                script = ptr(raw, p + 16)
                trainer = struct.unpack_from("<H", raw, script + 3)[0] if raw[script] == 0x5C else 0
                result[g, n, raw[p]] = (x, y, trainer, raw[p + 9], ptr(raw, header))
    assert len(result) == 17 and len({(g, n) for g, n, i in result}) == 12
    return result


def picture(core):
    return Image.frombytes("RGBA", (240, 160), ctypes.string_at(core.image(), 240 * 160 * 4)).convert("RGB")


def flag(game, key, value):
    c = game.c
    p = c.read32(0x030052CC) + 0x1E30 + key // 8
    bit = 1 << (key % 8)
    c.write8(p, (c.read8(p) & ~bit) | (bit if value else 0))
    assert game.flag(key) == value


def colors(core, start, count):
    def rgb(pixel):
        return tuple(((pixel >> offset) & 31) * 255 // 31 for offset in (0, 5, 10))
    return [rgb(core.read16(start + 2 * i)) for i in range(count)]


def background(core, data, layout, dest):
    # Static terrain, without the OAM actors. Use both layers and the palettes
    # loaded in the emulator for this map, including the FRLG bank split.
    w, h = struct.unpack_from("<II", data, layout)
    grid = struct.unpack_from(f"<{w*h}H", data, ptr(data, layout + 12))
    palettes = colors(core, 0x05000000, 256)
    tiles = bytes(core.read8(0x06000000 + i) for i in range(32768))
    banks = [ptr(data, ptr(data, layout + a) + 12) for a in (16, 20)]
    cut = 640 if data[layout + 24] == 1 else 512
    canvas = Image.new("RGB", (16 * w, 16 * h))
    cache = {}
    for cell, word in enumerate(grid):
        index = word & 1023
        if index not in cache:
            bank = banks[int(index >= cut)]
            base = 16 * (index if index < cut else index - cut)
            tile = Image.new("RGB", (16, 16))
            for q, entry in enumerate(struct.unpack_from("<8H", data, bank + base)):
                for i in range(64):
                    x, y = i % 8, i // 8
                    px, py = 7 - x if entry & 1024 else x, 7 - y if entry & 2048 else y
                    b = tiles[32 * (entry & 1023) + 4 * py + px // 2]
                    ink = (b >> (4 * (px % 2))) & 15
                    if q < 4 or ink:
                        tile.putpixel((8 * (q % 2) + x, 8 * (q // 2 % 2) + y),
                                      palettes[16 * (entry >> 12) + ink])
            cache[index] = tile
        canvas.paste(cache[index], (16 * (cell % w), 16 * (cell // w)))
    canvas.save(dest)


def poses(core, frames, palette, dest):
    colors16 = colors(core, 0x05000200 + palette * 32, 16)
    sheet = Image.new("RGB", (160, 32), (200, 212, 232))
    for i, frame in enumerate(frames):
        for pos, b in enumerate(frame):
            row, col = divmod(pos, 32)
            x, y = 16 * i + 8 * (row % 2) + 2 * (col % 4), 8 * (row // 2) + col // 4
            for dx in range(2):
                ink = (b >> (dx * 4)) & 15
                if ink:
                    sheet.putpixel((x + dx, y), colors16[ink])
    sheet.save(dest)


def check_frame(game, local, frames):
    core = game.c
    for _ in range(120):
        pos = game.actors().get(str(local))
        if pos:
            px, py = game.position()
            x, y = pos
            matches = []
            for address in range(0x07000000, 0x07000400, 8):
                a = core.read16(address)
                b = core.read16(address + 2)
                if a & 0xC300 != 0x8000 or b & 0xC000 != 0x8000:
                    continue
                if (b & 511, a & 255) != (112 + 16 * (x - px), 56 + 16 * (y - py)):
                    continue
                attr = core.read16(address + 4)
                start = 0x06010000 + 32 * (attr & 1023)
                frame = bytes(core.read8(start + i) for i in range(256))
                if frame in frames:
                    matches.append(dict(xy=pos, player=[px, py], pose=frames.index(frame),
                                        sha256=sha(frame), palette=attr >> 12, flip=bool(b & 4096)))
            if len(matches) == 1:
                return matches[0]
        core.frames(4, 0)
    raise ValueError((game.location(), local, game.position(), game.actors()))


def walk(game, dx):
    x, y = game.position()
    key = RIGHT if dx > 0 else LEFT
    for _ in range(40):
        if [x + dx, y] in game.actors().values():
            game.c.frames(40, 0)
            continue
        for _ in range(12):
            game.c.frames(2, key)
            if game.position() != (x, y):
                break
        game.c.frames(55, 0)
        if not game.unlocked():
            game.resume_walk()
        if game.position() != (x, y):
            break
    assert game.position() == (x + dx, y) and game.unlocked(), (game.location(), x, y, dx, game.position())


def check_visit(game, local, frames, out, key, x, y):
    core = game.c
    origin = game.position()
    # Stay on the open side of the walls in Rock Tunnel and Ruin Valley.
    edges = {"35-81-7": (-2, 0), "37-57-6": (-2, 0), "35-82-6": (0, 2)}
    left, right = edges.get(key, (-1, 1))
    visits = {}
    for label, dest in (("oeste", left), ("leste", right), ("volta", 0)):
        while game.position()[0] != origin[0] + dest:
            walk(game, 1 if game.position()[0] < origin[0] + dest else -1)
        visits[label] = check_frame(game, local, frames)
        picture(core).save(out / f"{key}-{label}.png")
        if label == "leste":
            visits["save"] = game.save_continue(out / f"{key}.sav")
            assert game.position() == (x + dest, y + 1)
            visits["continue"] = check_frame(game, local, frames)
            picture(core).save(out / f"{key}-continue.png")
    assert game.position() == origin
    game.press(UP, 1, 21)
    for _ in range(1000):
        if game.actors().get(str(local)) == [x, y]:
            core.frames(20, 0)
            if game.actors().get(str(local)) == [x, y]:
                break
        core.frames(10, 0)
    else:
        raise ValueError((key, "NPC fora da posição", game.actors()))
    game.press(1, 2, 80)
    assert not game.unlocked() and game.position() == origin, (key, game.actors(), game.position())
    visits["interacao"] = check_frame(game, local, frames)
    picture(core).save(out / f"{key}-interacao.png")
    for _ in range(40):
        if game.unlocked():
            break
        game.press(2, 2, 50)
    assert game.unlocked() and game.position() == origin, (key, game.location(), game.position())
    return visits


def record(game, raw, table, out):
    frames = [raw[i:i + 256] for i in range(START, END, 256)]
    core = game.c
    result = {}
    seen = set()
    # Prepared post-battle states keep line-of-sight triggers out of camera checks.
    for x, y, trainer, _move, _layout in table.values():
        if trainer:
            flag(game, 0x500 + trainer, True)
    flag(game, 0x1858, False)
    core.write16(core.read32(0x030052CC) + 0x2198 + 2 * 0x21, 250)  # Repel
    for (g, n, local), (x, y, trainer, movement, layout) in table.items():
        key = f"{g}-{n}-{local}"
        place(game, (g, n), x, y + 1, dialogue=True)
        core.frames(100, 0)
        case = result[key] = dict(origin=[x, y], trainer=trainer, movement=movement)
        case["camera"] = check_frame(game, local, frames)
        if (g, n) not in seen:
            background(core, raw, layout, out / f"terreno-{g}-{n}.png")
            seen.add((g, n))
        if key == "37-28-5":
            poses(core, frames, case["camera"]["palette"], out / "poses.png")
        picture(core).save(out / f"{key}.png")
        print(key, case["camera"]["xy"], case["camera"]["pose"], flush=True)
        case["visits"] = check_visit(game, local, frames, out, key, x, y)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("roms", "lib", "out"):
        parser.add_argument(name, type=Path)
    parser.add_argument("edition", choices=("Normal", "Hard"))
    parser.add_argument("--base", action="store_true")
    a = parser.parse_args()
    ed = a.edition
    rom = a.roms.resolve() / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    raw = rom.read_bytes()
    row = json.loads((PACK / "manifest.json").read_bytes())[ed]
    assert sha(raw) == row["parent_sha256" if a.base else "rom_sha256"]
    core = ctypes.CDLL(str(a.lib.resolve()))
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    table = inventory(raw)
    folder = a.out / ed / ("antes" if a.base else "depois")
    folder.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as temp:
        save = Path(temp) / "start.sav"
        save.write_bytes((ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav").read_bytes())
        game = Regional(core, rom, save, Path(temp), FIELD)
        game.inputs, game.steps, game.meta = [], [], {}
        try:
            game.fast_text()
            results = record(game, raw, table, folder)
        finally:
            core.stop()
        report = dict(rom=sha(raw), seed=sha(save.read_bytes()), cases=results)
        (folder / "data.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python sem -O")
    main()
