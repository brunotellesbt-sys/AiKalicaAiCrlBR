"""Testar todas as casas com os dois lados livres e reproduzir a falha da ponte."""

import ctypes
import json
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from triagem import ROMS
from voltas import (
    MANIFEST,
    MOVES,
    OUT,
    SEED,
    Run,
    capture,
    place_outside,
    prepare,
    rows,
    step,
)


def sample(ed, lib, output):
    core = ctypes.CDLL(lib)
    core.image.restype = ctypes.c_void_p
    dest = Path(output) / ed
    dest.mkdir(parents=True, exist_ok=True)
    rom = (ROMS / f"Pokemon-Journey-Gen1-4-{ed}.gba").resolve()
    seed = SEED / f"{ed.lower()}-24-insignias.sav"
    sha = sha256(rom.read_bytes()).hexdigest()
    assert sha == json.loads(MANIFEST.read_bytes())[ed]["rom_sha256"]
    report = {
        "rom": sha,
        "semente": sha256(seed.read_bytes()).hexdigest(),
        "saltos": {},
    }
    with TemporaryDirectory() as td:
        game = Run(core, rom, seed, Path(td), 0x081A7A31)
        try:
            for row in rows(OUT / "saltos.tsv"):
                if not row["id_ia4"] or row["retorno_estatico"] == "-2":
                    continue
                g, n, x, y = (int(row[k]) for k in ("grupo", "numero", "x", "y"))
                dx, dy, key = MOVES[row["sentido"][0].upper()]
                start = x - dx, y - dy
                tag = f"{g}-{n}_{x}-{y}"
                prepare(game)
                place_outside(game, (g, n), *start)
                core.frames(32, 0)
                assert game.unlocked() and game.position() == start
                game.press(key, hold=12, wait=58)
                end = game.position()
                assert (
                    end == (x + dx, y + dy)
                    and game.location() == (g, n)
                    and game.unlocked()
                ), tag
                report["saltos"][tag] = [*start, *end]
                if tag == "24-0_3-37":
                    # O salto pode terminar antes da transição para a escada.
                    core.frames(300, 0)
                    report["apos_escada"] = [*game.location(), *game.position()]
                    assert report["apos_escada"] == [98, 14, 7, 4]
                    assert game.unlocked()
            assert len(report["saltos"]) == 166
            # A busca antiga confundiu o tabuleiro com a passagem inferior.
            prepare(game)
            place_outside(game, (24, 44), 25, 12)
            game.press(32, hold=12, wait=58)
            assert game.position() == (23, 12)
            bad = []
            for direction in "OONNNLLLL":
                dx, dy, key = MOVES[direction]
                x, y = game.position()
                step(game, key, (x + dx, y + dy))
                bad.append([*game.position(), core.read8(0x0200159B) & 15])
            assert game.position() == (25, 9)
            game.press(128, hold=12, wait=45)
            assert (
                game.unlocked()
                and game.position() == (25, 9)
                and game.location() == (24, 44)
            )
            bad.append([*game.position(), core.read8(0x0200159B) & 15])
            capture(core).save(dest / "ponte-bloqueada.png")
            report["controle"] = {
                "ponto": "24-44_24-12",
                "tentativa": "OONNNLLLLSSS",
                "observado": bad,
            }
            (dest / "amostra.json").write_text(
                json.dumps(report, ensure_ascii=False) + "\n"
            )
            print(ed, len(report["saltos"]), bad[-1], flush=True)
        finally:
            core.stop()


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use sem -O")
    sample(*sys.argv[1:])
