"""Documenta o defeito no par #230. Posicionamento assistido, quadros nativos."""

import argparse
import ctypes
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "provas-ia2-gen1-4/crise-sootopolis"
sys.path.insert(0, str(BASE))
from duas_ligas import Regional
from seguir import DOWN, FIELD, LEFT, RIGHT, UP

# Cena, mapa, posição preparada, movimentos, posição final e estado esperado.
SCENES = (
    ("01", (0, 13), (17, 19), [(UP, 1)], (17, 19), False),
    ("02", (0, 13), (2, 23), [(DOWN, 12), (UP, 1)], (2, 24), False),
    ("03", (0, 30), (10, 40), [], (10, 40), True),
    ("04", (0, 19), (38, 15), [(LEFT, 1)], (38, 15), False),
    ("05", (37, 0), (17, 25), [(RIGHT, 12), (UP, 1)], (18, 25), True),
    ("06", (37, 8), (7, 15), [(UP, 1)], (7, 15), False),
    ("07", (37, 30), (19, 36), [(LEFT, 1)], (19, 36), False),
    ("08", (37, 30), (19, 57), [], (19, 57), False),
    ("09", (37, 30), (16, 86), [(LEFT, 1)], (16, 86), False),
    ("10", (0, 29), (1, 16), [(LEFT, 12), (LEFT, 60)], (0, 16), True),
    ("10-queda", (0, 29), (12, 13), [(UP, 1)], (12, 13), True),
    ("11", (87, 3), (22, 52), [(UP, 1)], (22, 52), False),
    ("15-fim", (37, 10), (24, 16), [], (24, 16), False),
)
EARLY = (
    ("12", (37, 0), (13, 26), [(DOWN, 60)], (13, 26), False),
    ("13", (37, 28), (11, 43), [], (11, 43), False),
    ("15", (37, 10), (24, 16), [], (24, 16), False),
)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def capture(core, edition, rom, out):
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as temp:
        save = Path(temp) / "base.sav"
        record = dict(rom=digest(rom), cenas=[])
        with ZipFile(BASE / f"ilhas-228/balcao/{edition}.zip") as archive:
            save.write_bytes(archive.read("A/lilycove.sav"))
        series(core, rom, save, out, SCENES, record, True)
        with ZipFile(HERE.parent / "integracao-ia1-pos-210/provas/saves.zip") as archive:
            save.write_bytes(archive.read(f"{edition}/Pallet.sav"))
        series(core, rom, save, out, EARLY, record, False)
        with ZipFile(HERE.parent / f"integracao-ia1-pos-210/provas/aberturas-{edition}.zip") as archive:
            save.write_bytes(archive.read("02/2.sav"))
        rival(core, rom, save, out, record)
    (out / "registro.json").write_text(json.dumps(record, indent=2) + "\n")


def series(core, rom, save, out, scenes, complete, postgame):
    game = Regional(core, rom, save, save.parent, FIELD)
    game.output = out
    game.inputs, game.steps, game.meta = [], [], {}
    try:
        game.fast_text()
        for name, loc, start, moves, target, surf in scenes:
            game.warp(loc, *start)
            core.frames(140, 0)
            for key, frames in moves:
                game.press(key, frames, 42)
            actual = (game.location(), game.position(), game.surfing())
            if actual != (loc, target, surf) or not game.unlocked():
                raise ValueError((name, actual, game.unlocked()))
            row = game.photo(name)
            row.update(inicio=start, botoes=moves, surf=surf, sha256=digest(out / row["arquivo"]))
            badges = game.progress()["insignias"]
            if badges != ([255] * 3 if postgame else [0] * 3) or game.flag(0x181B) != postgame:
                raise ValueError((name, badges, game.flag(0x181B)))
            row.update(save=digest(save), insignias=badges, flag_181b=game.flag(0x181B))
            complete["cenas"].append(row)
    finally:
        core.stop()


# O mesmo save de Leaf visita os quatro portos, recusando cada convite com B.
PORTS = (
    ("16-lavender", (76, 17), (12, 42), RIGHT),
    ("16-vermilion", (37, 5), (23, 32), LEFT),
    ("16-one", (37, 46), (27, 6), RIGHT),
    ("16-slateport", (0, 1), (26, 15), UP),
)


def rival(core, rom, save, out, record):
    game = Regional(core, rom, save, save.parent, FIELD)
    game.output = out
    game.inputs, game.steps, game.meta = [], [], {}
    try:
        game.fast_text()
        for name, loc, start, key in PORTS:
            game.warp(loc, *start)
            core.frames(140, 0)
            moves = [(key, 1, 42), (1, 2, 90), (1, 2, 100)]
            for button, frames, wait in moves:
                game.press(button, frames, wait)
            # STR_VAR_1 recebe o nome do rival antes da opção de duelo.
            rival_name = bytes(core.read8(0x0203B4A8 + i) for i in range(8))
            state = game.progress()
            if (game.location() != loc or game.position() != start or game.unlocked()
                    or state["protagonista"] != 2 or state["insignias"] != [0, 0, 0]
                    or game.var(0x4083) != 0 or rival_name != bytes.fromhex("bc cc bf c8 be bb c8 ff")):
                raise ValueError((name, state, rival_name))
            row = game.photo(name)
            row.update(save=digest(save), sha256=digest(out / row["arquivo"]),
                       inicio=start, comandos=moves, recusa=[2, 2, 100],
                       protagonista="Leaf", rival="BRENDAN", insignias=state["insignias"],
                       var_4083=game.var(0x4083), surf=game.surfing(), flag_181b=game.flag(0x181B))
            game.press(2, 2, 100)
            if not game.unlocked() or game.var(0x4083) != 0:
                raise ValueError((name, "recusa"))
            record["cenas"].append(row)
    finally:
        core.stop()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ponte")
    parser.add_argument("roms", type=Path)
    parser.add_argument("saida", type=Path)
    args = parser.parse_args()
    core = ctypes.CDLL(args.ponte)
    core.read32.restype = ctypes.c_uint32
    core.image.restype = ctypes.c_void_p
    for edition in ("Normal", "Hard"):
        rom = args.roms / f"Pokemon-Journey-Gen1-4-{edition}.gba"
        capture(core, edition, rom.resolve(), args.saida / edition)
