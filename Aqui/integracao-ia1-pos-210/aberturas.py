"""Repetir as 24 partidas da IA 6 a partir de memória vazia na campanha do #215."""

import argparse
import ctypes
import json
import os
from pathlib import Path
from runpy import run_path
import struct
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "ia6-kanto/quatro-aberturas"
PACK = HERE.parents[1] / "mods/hoenn/gen1-4-fachadas-tutor"
api = run_path(str(SOURCE / "conferir.py"))
digest = api["digest"]
# Os registros originais usam a numeração do RetroPad. mGBA espera os bits do GBA.
BUTTONS = {0: 0, 1: 2, 8: 8, 16: 64, 32: 128, 64: 32, 128: 16, 256: 1}
STREETS = {2: (25, 12, 37, 1), 10: (19, 10, 37, 12), 18: (5, 8, 0, 10)}


def expected(home):
    _, _, _, _, room, pos, _ = api["HOMES"][home]
    door = (9 if home == 18 else 4, 8, *room)
    return [list(point) for point in ((*pos, *room), door, STREETS[home], door, STREETS[home])]


def route(z, home, hero):
    row = json.loads(z.read(f"casas/{home:02}/{hero}/resultado.json"))
    assert row["input"] == digest(api["BLANK"])
    assert row["before"]["hero"] == hero and row["home"] == home
    # A correção do #206 deixa o personagem no centro do tapete de One Island.
    cold = (json.loads(z.read(f"conjunta/retomada/{hero}/resultado.json"))["controls"]
            if home == 10 else row["cold"])
    api["controls"](row, 0)
    api["controls"]({"controls": cold}, 0)
    return row, cold


def battery(raw, source):
    version, slot, _ = api["sections"](raw)
    assert version == 1
    block = slot[1]
    # Novos iniciais têm IVs próprios. Conferir nível, espécie, golpes e HP cheio.
    level, hp, maximum = struct.unpack_from("<BxHH", block, 0x238 + 84)
    assert level == 5 and hp == maximum and 19 <= hp <= 21
    ref = source["before"]
    starter, = ref["party"]
    assert starter["species"] == (252 if ref["home"] == 18 else 1)
    state = dict(ref, party=[dict(starter, hp=hp, max_hp=maximum)])
    api["check_state"](raw, state)
    opts = slot[0]
    save = b"".join(slot[i][:3968] for i in (1, 2, 3))
    assert list(struct.unpack_from("<hhBB", save)) == expected(state["home"])[0]
    assert opts[16] == state["gender"] == (state["hero"] - 1) % 2
    assert api["u16"](save, 8600 + 2 * 0xf7) == state["home"]
    assert all(save[7728 + f // 8] & (1 << (f % 8)) for f in (0xe3, 0x1173))
    mask = api["u16"](opts, 0xb4)
    pocket = struct.iter_unpack("<HH", save[0xf10:0x1090])
    assert [q ^ mask for item, q in pocket if item == 710] == state["rods"] == [1]
    return state, block[0x238:0x238 + 100]


def play(c, rom, path, source, cold):
    assert c.start(os.fsencode(rom))
    try:
        for _, frames, key in source["controls"]:
            c.frames(frames, BUTTONS[key])
        assert c.export_save(os.fsencode(path))
    finally:
        c.stop()
    raw = path.read_bytes()
    state, starter = battery(raw, source)
    points = []
    assert c.start(os.fsencode(rom))
    try:
        assert c.load_save(os.fsencode(path))
        for start, frames, key in cold:
            c.frames(frames, BUTTONS[key])
            if start <= 1900 or key or frames < 170:
                continue
            base, opts = c.read32(0x030052CC), c.read32(0x030052D0)
            points.append([c.read16(base), c.read16(base + 2), c.read8(base + 4), c.read8(base + 5)])
            assert c.read16(base + 8600 + 2 * 0x5f) == state["hero"]
            assert c.read16(base + 8600 + 2 * 0xf7) == state["home"]
            assert c.read8(opts + 30) & 7 == 2
            assert bytes(c.read8(0x020365CC + j) for j in range(100)) == starter
            mask = c.read16(opts + 0xb4)
            rods = [c.read16(base + i + 2) ^ mask for i in range(0xF10, 0x1090, 4) if c.read16(base + i) == 710]
            assert rods == [1]
        assert points == expected(state["home"]), points
    finally:
        c.stop()
    return raw, points


def run(edition, folder, core=None, games=None):
    meta = json.loads((PACK / "manifest.json").read_bytes())[edition]
    filename = f"aberturas-{edition}.zip"
    if core:
        rom = games / f"Pokemon-Journey-Gen1-4-{edition}.gba"
        assert digest(rom.read_bytes()) == meta["rom_sha256"]
    with ZipFile(SOURCE / f"{edition}.zip") as z, TemporaryDirectory() as tmp, \
            ZipFile(folder / filename, "w" if core else "r", compression=ZIP_DEFLATED) as out:
        rows = []
        for home in STREETS:
            for hero in range(1, 5):
                source, cold = route(z, home, hero)
                name = f"{home:02}/{hero}.sav"
                if core:
                    raw, points = play(core, rom, Path(tmp) / f"{home}-{hero}.sav", source, cold)
                    out.writestr(name, raw)
                    print(edition, home, hero, points[-1], flush=True)
                else:
                    raw, points = out.read(name), expected(home)
                state, starter = battery(raw, source)
                rows.append(dict(arquivo=name, sha256=digest(raw), protagonista=hero, casa=home,
                                 inicial=state["party"][0], dados_inicial=digest(starter), vara=state["rods"],
                                 percurso=points, quadros=sum(f for _, f, _ in source["controls"] + cold)))
        result = dict(rom=meta["rom_sha256"], partidas=rows)
        if core:
            out.writestr("resultado.json", json.dumps(result, indent=2) + "\n")
        else:
            assert len(out.namelist()) == 13 and json.loads(out.read("resultado.json")) == result
            print(edition, "· 12 partidas novas, quatro protagonistas, três casas e Continue")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("games", type=Path)
    parser.add_argument("bridge", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("edition", choices=["Normal", "Hard"])
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    run(args.edition, args.out, ctypes.CDLL(str(args.bridge.resolve())), args.games.resolve())
