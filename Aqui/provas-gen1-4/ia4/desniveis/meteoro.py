"""Nove voltas completas pelas rotas 114 e 115, cobrindo as 34 bordas de 24.0."""

import ctypes
import json
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from travessia import keypress, state
from triagem import ROMS
from voltas import MANIFEST, MOVES, OUT, SEED, Run, capture, place_outside, rows

NORTE = [0, 29, 8, 64]
SUL = [0, 30, 27, 38]
PONTE = "O" * 13
DESCIDA = "SSOSOOOOOOSOSSSOSSS"
SUBIDA = "LLLLLLLNNNNNNNNNNNOOOONOOONNNNNLLLLLLLNNLNN" + "L" * 13


def lateral(dx):
    return "L" * dx if dx >= 0 else "O" * (-dx)


def circuit(i):
    # As fileiras têm 3, 6, 7, 9 e 9 opções. Ao pousar, alinhar-se
    # horizontalmente antes do salto seguinte, sem sair da sala.
    columns = [5 + i % 3, 4 + i % 6, 4 + i % 7, 3 + i, 3 + i]
    x = 5
    keys = "n" + PONTE + DESCIDA
    for col in columns:
        keys += lateral(col - x) + "p"
        x = col
    return keys + lateral(6 - x) + "Ss", "n" + SUBIDA + "s"


def play(ed, lib, output, romdir=ROMS, manifest=MANIFEST):
    core = ctypes.CDLL(lib)
    core.image.restype = ctypes.c_void_p
    dest = Path(output) / ed / "meteoro"
    dest.mkdir(parents=True, exist_ok=True)
    rom = Path(romdir, f"Pokemon-Journey-Gen1-4-{ed}.gba").resolve()
    seed = SEED / f"{ed.lower()}-24-insignias.sav"
    sha = sha256(rom.read_bytes()).hexdigest()
    assert sha == json.loads(Path(manifest).read_bytes())[ed]["rom_sha256"]
    cases = {
        (int(r["x"]), int(r["y"]))
        for r in rows(OUT / "saltos.tsv")
        if r["id_ia4"] and r["grupo"] == "24" and r["numero"] == "0"
    }
    assert len(cases) == 34
    rec = {
        "edicao": ed,
        "rom": sha,
        "semente": sha256(seed.read_bytes()).hexdigest(),
        "circuitos": [],
    }
    seen = set()
    with TemporaryDirectory() as td:
        g = Run(core, rom, seed, Path(td), 0x081A7A31)

        def shot(name):
            capture(core).save(dest / f"{name}.png")

        def save(name):
            rec[name] = g.save_continue(dest / f"{name}.sav")
            assert g.unlocked() and state(g)[:4] == NORTE and g.var(0x40BF) == 1
            shot(name)

        def walk(keys, stage=1):
            log = []
            for k in keys:
                before = state(g)
                dx, dy, button = MOVES["S" if k == "p" else k.upper()]
                if k == "p":
                    pt = (before[2], before[3] + 1)
                    assert before[:2] == [24, 0] and pt in cases
                    dy = 2
                expected = before[:2] + [before[2] + dx, before[3] + dy]
                if k == "n":
                    assert before[:4] in (NORTE, SUL)
                    expected = (
                        [24, 0, 27, 18] if before[:4] == NORTE else [24, 0, 6, 39]
                    )
                if k == "s":
                    assert before[:4] in ([24, 0, 27, 18], [24, 0, 6, 39])
                    expected = NORTE if before[2] == 27 else SUL
                keypress(g, button, 300 if k in "ns" else 32 if k == "p" else 0)
                if k == "p" and pt == (3, 37):
                    # O pouso na escada de 24.0 abre 98.14 automaticamente.
                    core.frames(280, 0)
                    shot("entrada-98-14")
                    rec["escada"] = [state(g)]
                    assert state(g)[:4] == [98, 14, 7, 4] and g.unlocked(), state(g)
                    keypress(g, MOVES["N"][2], 300)
                    assert state(g)[:4] == [24, 0, 3, 38] and g.unlocked(), state(g)
                    shot("volta-98-14")
                    rec["escada"].append(state(g))
                after = state(g)
                assert after[:4] == expected and after[-1] == 1, (
                    len(log),
                    before,
                    k,
                    expected,
                    after,
                )
                assert g.unlocked() and g.var(0x40BF) == stage and g.var(0x4021) > 0, (
                    before,
                    k,
                    after,
                )
                if k == "p":
                    if pt not in seen:
                        shot(f"pouso-{pt[0]}-{pt[1]}")
                    seen.add(pt)
                log.append(after)
            return log

        try:
            # Concluir a cena com A antes das medidas, sem escrever na variável.
            core.write16(core.read32(0x030052CC) + 0x2198 + 2 * 0x21, 2000)
            place_outside(g, (0, 29), 8, 64)
            assert g.var(0x40BF) == 0
            walk("n" + PONTE[:-1], 0)
            keypress(g, MOVES["O"][2])
            assert not g.unlocked() and g.position() == (14, 18)
            shot("cena")
            for i in range(150):
                g.press(1, hold=2, wait=46)
                if g.unlocked():
                    break
            assert g.unlocked() and g.position() == (13, 18) and g.var(0x40BF) == 1
            rec["confirmacoes"] = i + 1
            walk("L" * 14 + "s")
            save("partida")
            for i in range(9):
                ida, volta = circuit(i)
                down = walk(ida)
                assert state(g)[:4] == SUL
                shot(f"115-{i}")
                up = walk(volta)
                assert state(g)[:4] == NORTE
                shot(f"114-{i}")
                rec["circuitos"].append(
                    {"ida": down, "volta": up, "botoes": [ida, volta]}
                )
                print(ed, i + 1, len(seen), flush=True)
            assert seen == cases
            save("retorno")
            (dest / "percurso.json").write_text(
                json.dumps(rec, ensure_ascii=False) + "\n"
            )
        except Exception:
            shot("erro")
            raise
        finally:
            core.stop()


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use sem -O")
    play(*sys.argv[1:])
