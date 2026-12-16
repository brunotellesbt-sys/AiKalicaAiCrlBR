from pathlib import Path
import sys, traceback

root = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(root / "Aqui/provas-gen1-4/ia3/rota114"), str(root / "tools/hoenn")]
from travessias import Voyage, HERE, Campaign, FIELD, bridge, digest
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import ctypes, json
from costa import RIVER, REVERSE, Coast
from travessias import SEA
from ligacao import ARCHIVE

_, lib, roms, output, *args = sys.argv
lane = int(args[0]) if args else 0
assert lane in (0, 1, 2)


def offset(pos):
    return (*pos[:3], pos[3] + lane)


core = bridge(Path(lib))
core.read32.restype = ctypes.c_uint32
failed = []
assert digest((HERE / "provas.zip").read_bytes()) == ARCHIVE
with ZipFile(HERE / "provas.zip") as z:
    for ed in ("Normal", "Hard"):
        rom = Path(roms).resolve() / f"Pokemon-Journey-Gen1-4-{ed}.gba"
        for mode in ("mar", "sem"):
            out = Path(output) / ed / mode
            out.mkdir(parents=True)
            with TemporaryDirectory() as tmp:
                seed = z.read(
                    f"{ed}/{mode}/" + ("mar.sav" if mode == "mar" else "rio.sav")
                )
                file = Path(tmp) / "origem.sav"
                file.write_bytes(seed)
                game = Voyage(core, rom, file, Path(tmp), FIELD)
                game.table, game.coast = (
                    Campaign(rom).symbols(),
                    Coast(rom.read_bytes()),
                )
                game.out, game.track, game.buttons, game.steps = out, [], [], []
                game.files, game.saves, game.atlas = {}, {}, {}
                game.version = game.var(0x40DC)
                try:
                    game.observe(SEA if mode == "mar" else RIVER)
                    game.travel("D" * lane)
                    game.observe(offset(SEA if mode == "mar" else RIVER))
                    game.snap("inicio")
                    game.chart("origem")
                    way = "R" if mode == "mar" else "L"
                    for i in range(65):
                        game.travel(way)
                        if i in (0, 1, 7, 15, 23, 31, 39, 47, 55, 62, 63, 64):
                            game.snap(f"{i + 1:02d}-trajeto")
                            game.chart(f"{i + 1:02d}")
                        if i in (0, 31, 64):
                            game.resume(f"save-{i + 1}")
                    game.observe(offset(RIVER if mode == "mar" else SEA))
                    game.travel("".join(REVERSE[way] for _ in range(65)))
                    game.observe(offset(SEA if mode == "mar" else RIVER))
                    game.travel("U" * lane)
                    game.observe(SEA if mode == "mar" else RIVER)
                    game.resume("volta")
                    print(ed, mode, "OK")
                except AssertionError as error:
                    game.snap("falha")
                    if (
                        mode != "mar"
                        or game.steps
                        or error.args != (((95, 67, 7, 17), SEA, True),)
                    ):
                        raise
                    failed.append((ed, mode))
                    traceback.print_exc()
                finally:
                    report = dict(
                        rom=digest(rom.read_bytes()),
                        seed=digest(seed),
                        files=game.files,
                        steps=game.steps,
                        track=game.track,
                        buttons=game.buttons,
                        saves=game.saves,
                        atlas=game.atlas,
                    )
                    (out / "sonda.json").write_text(json.dumps(report, indent=1) + "\n")
                    core.stop()
if failed:
    assert failed == [("Normal", "mar"), ("Hard", "mar")]
    raise SystemExit(2)
