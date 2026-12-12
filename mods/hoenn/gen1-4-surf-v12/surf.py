"""Save the three lanes in #200 and replay the v12 rescues and crossings by controller."""

from pathlib import Path
from zipfile import ZipFile
from tempfile import TemporaryDirectory
import argparse
import ctypes
import sys
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ia3 = ROOT / "Aqui/provas-gen1-4/ia3/pilotos"
sys.path.insert(0, str(ia3))
from percorrer import (
    BUTTONS,
    AFTER,
    DIRECTIONS,
    START,
    TARGETS,
    AVATAR,
    FIELD,
    Run,
    Fields,
    grid_word,
    digest,
    CARDINAL,
)
from test_lavender_save_migration import latest_save_block

if not __debug__:
    raise RuntimeError("Execute com as verificações de Python habilitadas")
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("parents", type=Path)
parser.add_argument("games", type=Path)
parser.add_argument("bridge", type=Path)
parser.add_argument("output", type=Path)
parser.add_argument("--varas-sevii", action="store_true", help="Testar a campanha com pesca e casas")
args = parser.parse_args()
core = ctypes.CDLL(str(args.bridge.resolve()))
core.image.restype = ctypes.c_void_p
out = args.output
out.mkdir(parents=True, exist_ok=True)


def replay(parent, rom, view, e, case, arch, info, tmp):
    proof = info["v12"]["cases"][case]
    original = info["v12"]["birth"][case]["v11"]
    seed = tmp / "191.sav"
    seed.write_bytes(arch.read(e + "/birth/" + case + "-v11.sav"))
    assert digest(seed) == original["save_sha256"] and original["at"] == list(START[case])
    name, x, y = START[case]
    before = out / f"{e}-{case}-200.sav"
    game = Run(core, parent, seed, tmp, FIELD)
    try:
        for step in range(2):
            assert game.var(0x40DC) == 11 and core.read8(AVATAR) & 8 and game.unlocked()
            assert view.names[game.location()] == name and game.position() == (x, y)
            if not step:
                game.save_continue(before)
    finally:
        core.stop()
    seed = before
    assert proof["steps"][0] == list(TARGETS[case])
    saved = out / f"{e}-{case}-v12.sav"
    game = Run(core, rom, seed, tmp, FIELD)

    def observe(point):
        name, x, y = point
        assert view.names[game.location()] == name and game.position() == (x, y), (
            point,
            game.location(),
            game.position(),
        )
        assert game.var(0x40DC) == 12 and game.unlocked() and core.read8(AVATAR) & 8
        word = grid_word(core, x, y)
        assert word >> 10 == 4 and word == view.word(name, x, y)

    try:
        observe(TARGETS[case])
        game.save_continue(saved)
        observe(TARGETS[case])
        assert (
            latest_save_block(seed.read_bytes())[0x1E30:0x2198]
            == latest_save_block(saved.read_bytes())[0x1E30:0x2198]
        )
        path = proof["steps"]
        i = 0
        transitions = []
        blocked = 0
        for instruction in AFTER[case]:
            direction = DIRECTIONS[instruction[0]]
            count = int(instruction[1:])
            dx, dy = CARDINAL[direction]
            if not count:
                assert grid_word(core, path[i][1] + dx, path[i][2] + dy) & 0xC00
                game.press(BUTTONS[direction], 72, 32)
                blocked += 1
                observe(path[i])
            for _ in range(count):
                p, q = path[i : i + 2]
                if p[0] != q[0]:
                    assert grid_word(core, p[1] + dx, p[2] + dy) == view.word(*p)
                    transitions.append([p, q])
                game.walk(direction, 1)
                core.frames(35, 0)
                observe(q)
                if p[0] != q[0]:
                    assert grid_word(core, q[1] - dx, q[2] - dy) == view.word(*q)
                    core.frames(48, 0)
                    observe(q)
                i += 1
        assert (
            i == len(path) - 1
            and path[0] == path[-1]
            and len(transitions) == len(proof["seams"])
            and blocked == len(proof["bumps"])
        )
        print(e, case, i, "passos", len(transitions), "divisas", flush=True)
        return dict(
            save_200=digest(seed),
            save_v12=digest(saved),
            arquivo=saved.name,
            origem=original["at"],
            inicio_e_fim=TARGETS[case],
            colisoes=blocked,
            passos=i,
            fronteiras=transitions,
            bytes_flags_preservados=872,
        )
    finally:
        core.stop()


records = {}
with ZipFile(ia3 / "provas.zip") as arch:
    for e in ("Normal", "Hard"):
        rom = args.games.resolve() / f"Pokemon-Journey-Gen1-4-{e}.gba"
        parent = args.parents.resolve() / rom.name
        row = json.loads((HERE / "manifest.json").read_bytes())[e]
        assert digest(parent) == row["parent_sha256"]
        if args.varas_sevii:
            combined = json.loads((HERE.parent / "gen1-4-varas-sevii/manifest.json").read_bytes())[e]
            assert combined["parent_sha256"] == row["rom_sha256"]
            row = combined
        assert digest(rom) == row["rom_sha256"]
        view = Fields(rom.read_bytes())
        info = json.loads(arch.read(e + "/percurso.json"))
        assert (
            info["birth_sha256"]
            == json.loads((HERE.parent / "gen1-4-birth-island/manifest.json").read_bytes())[e]["target"]
        )
        with TemporaryDirectory() as tmp:
            records[e] = dict(
                rom_sha256=digest(rom),
                geometria=12,
                trechos={
                    case: replay(parent, rom, view, e, case, arch, info, Path(tmp)) for case in AFTER
                },
            )
(out / "percursos.json").write_text(json.dumps(records, indent=2) + "\n")
