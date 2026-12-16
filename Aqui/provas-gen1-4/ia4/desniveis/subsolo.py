"""Volta pela sala subterrânea nas duas saídas da sequência de Meteor Falls 1F 2R."""

import ctypes
import json
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from meteoro import lateral
from travessia import keypress, state
from triagem import ROMS
from voltas import MANIFEST, MOVES, OUT, SEED, Run, capture, place_outside, rows

START = [24, 1, 4, 14]
LOWER = [24, 2, 18, 15]
UP = "LLLLNL" + "N" * 9 + "LLLNLLS"
BACK = "OOOSSSS" + "O" * 11 + "N" * 11 + "LNN"


def arrows(i):
    # Começar no alto à direita do corredor das escadas. Há uma rocha
    # em (18,12). Os seis primeiros percursos saem a oeste e os cinco
    # seguintes a leste, terminando na mesma escada.
    col = 14
    seq = UP
    for x in (14 + i % 6, 14 + i % 7, 13 + i % 9, 12 + i if i < 6 else min(22, 13 + i)):
        seq += lateral(x - col) + "p"
        col = x
    if i < 6:
        a, b = 11 + i % 4, 12 + i % 3
        seq += lateral(12 - col) + "SS" + lateral(a - 12) + "p" + lateral(b - a) + "Sp"
        seq += lateral(15 - b) + "SLLLSLLLSS"
    else:
        seq += lateral(19 + i - 6 - col) + "Sp" + lateral(6 - i) + "SSSLLLSSSSSO"
    return seq


def walk(g, keys, destination, seen, out):
    steps = []
    for i, k in enumerate(keys):
        before = state(g)
        dx, dy, button = MOVES["S" if k == "p" else k]
        if k == "p":
            pt = before[2], before[3] + 1
            assert before[:2] == [24, 1]
            dy = 2
        expected = before[:2] + [before[2] + dx, before[3] + dy]
        door = i == len(keys) - 1
        if door:
            assert expected == (
                [24, 1, 21, 23] if destination == LOWER else [24, 2, 5, 6]
            )
            expected = destination
        keypress(g, button, 300 if door else 32 if k == "p" else 0)
        after = state(g)
        assert after[:4] == expected and after[-1] == 1 and g.unlocked(), (
            i,
            before,
            k,
            expected,
            after,
        )
        assert g.var(0x4021) > 0
        if k == "p" and pt not in seen:
            capture(g.c).save(out / f"pouso-{pt[0]}-{pt[1]}.png")
            seen.add(pt)
        steps.append(after)
    return steps


def play(ed, lib, output):
    core = ctypes.CDLL(lib)
    core.image.restype = ctypes.c_void_p
    dest = Path(output) / ed / "subsolo"
    dest.mkdir(parents=True, exist_ok=True)
    rom = (ROMS / f"Pokemon-Journey-Gen1-4-{ed}.gba").resolve()
    seed = SEED / f"{ed.lower()}-24-insignias.sav"
    sha = sha256(rom.read_bytes()).hexdigest()
    assert sha == json.loads(MANIFEST.read_bytes())[ed]["rom_sha256"]
    cases = {
        (int(r["x"]), int(r["y"]))
        for r in rows(OUT / "saltos.tsv")
        if r["grupo"] == "24" and r["numero"] == "1" and r["retorno_estatico"] == "-1"
    }
    assert len(cases) == 44
    rec = {
        "edicao": ed,
        "rom": sha,
        "semente": sha256(seed.read_bytes()).hexdigest(),
        "circuitos": [],
    }
    seen = set()
    with TemporaryDirectory() as td:
        g = Run(core, rom, seed, Path(td), 0x081A7A31)

        def save(name):
            rec[name] = g.save_continue(dest / f"{name}.sav")
            assert g.unlocked() and state(g)[:4] == START
            capture(core).save(dest / f"{name}.png")

        try:
            origin = core.read32(0x030052CC)
            core.write16(origin + 0x2198 + 2 * 0x21, 2000)
            for trainer in (0x188, 0x2A9):
                flag = 0x500 + trainer
                ptr = origin + 0x1E30 + flag // 8
                core.write8(ptr, core.read8(ptr) | (1 << (flag % 8)))
            place_outside(g, (24, 1), 4, 14)
            save("partida")
            for i in range(11):
                seq = arrows(i)
                down = walk(g, seq, LOWER, seen, dest)
                capture(core).save(dest / f"escada-{i}.png")
                up = walk(g, BACK, START, seen, dest)
                rec["circuitos"].append(
                    {"ida": down, "volta": up, "botoes": [seq, BACK]}
                )
                print(ed, i + 1, len(seen), flush=True)
            assert seen == cases, (cases - seen, seen - cases)
            save("retorno")
            (dest / "percurso.json").write_text(
                json.dumps(rec, ensure_ascii=False) + "\n"
            )
        except Exception:
            capture(core).save(dest / "erro.png")
            raise
        finally:
            core.stop()


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use sem -O")
    play(*sys.argv[1:])
