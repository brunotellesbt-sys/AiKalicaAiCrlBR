"""Coast04 · reproduzir o desembarque no mar e testar a correção sobre a base do #371."""

import json
import sys
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory

from campo import HERE, ROOT, Atlas, Field


def run(lib, ed, out, roms=ROOT / "roms", layer="gen1-4-curvas-surf"):
    folder = out / ed / "ever"
    folder.mkdir(exist_ok=True, parents=True)
    build = run_path(str(ROOT / "mods/hoenn" / layer / "montar.py"))
    seed = HERE.parent / f"provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    active = roms / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    with TemporaryDirectory() as temp:
        tmp = Path(temp)
        base = tmp / "anterior.gba"
        base.write_bytes(build["parent"](active.read_bytes(), ed))
        assert build["install"](base.read_bytes(), ed) == active.read_bytes()
        for stage, rom in (("antes", base), ("depois", active)):
            atlas = Atlas(rom)
            f = Field(lib, rom, seed, tmp, folder, atlas)
            log = {
                "rom": sha256(atlas.g.data).hexdigest(),
                "passos": [],
                "baterias": {},
            }

            def step(
                action, n, x, y, tag=None, surf=True, *, log=log, f=f, stage=stage
            ):
                log["passos"].append(
                    f.check(action, n, x, y, surf, stage + "-" + tag if tag else None)
                )

            try:
                step("inicio", "Sea412", 1, 0, "aproximacao")
                step("N", "Coast04", 0, 7, "quina", stage == "depois")
                if stage == "depois":
                    step("O", "EverGrandeCity", 39, 68, "encosta")
                    for y in reversed(range(56, 68)):
                        step("N", "EverGrandeCity", 39, y)
                    step("N", "EverGrandeCity", 39, 56, "canto")
                    for y in range(57, 69):
                        step("S", "EverGrandeCity", 39, y)
                    step("S", "EverGrandeCity", 39, 68, "limite")
                    step("L", "Coast04", 0, 7)
                    path = folder / "quina.sav"
                    log["baterias"][path.name] = f.g.save_continue(path)
                    assert f.state() == (94, 4, 0, 7, True) and f.g.unlocked()
                    f.c.write16(f.c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 500)
                    step("O", "EverGrandeCity", 39, 68, "continue")
                    step("L", "Coast04", 0, 7)
                    step("S", "Sea412", 1, 0, "retorno")
                    for x in range(2, 7):
                        step("L", "Sea412", x, 0)
                        step("N", "Coast04", x - 1, 7, f"entrada-{x}")
                        step("S", "Sea412", x, 0)
                    for y in range(1, 8):
                        step("S", "Sea412", 6, y)
                    step("S", "Sea417", 6, 0, "sul")
                    step("N", "Sea412", 6, 7)
                    for y in reversed(range(7)):
                        step("N", "Sea412", 6, y)
                    step("N", "Coast04", 5, 7)
                    step("L", "Coast04", 5, 7, "pedras")
                    for y in reversed(range(1, 7)):
                        start = 5 if y % 2 == 0 else 0
                        step("N", "Coast04", start, y)
                        for x in range(4, -1, -1) if start else range(1, 6):
                            step("O" if start else "L", "Coast04", x, y)
                    step("N", "Coast04", 5, 1, "norte")
                    for x in (6, 7):
                        step("L", "Coast04", x, 1)
                    step("L", "Sea405", 0, 1, "leste")
                    step("O", "Coast04", 7, 1)
                    for y in range(2, 7):
                        step("S", "Coast04", 7, y)
                        step("O", "Coast04", 6, y)
                        step("L", "Coast04", 7, y)
                    visited = {(r[4], r[5]) for r in log["passos"] if r[1] == "Coast04"}
                    assert len(visited) == 54
                    step("inicio", "Sea417", 0, 2)
                    step("O", "EverGrandeCity", 39, 71, "entrada")
                    step("O", "EverGrandeCity", 38, 71)
                    step("N", "EverGrandeCity", 38, 70, "pe")
                    step("N", "EverGrandeCity", 38, 70)
                    step("S", "EverGrandeCity", 38, 71)
                    step("L", "EverGrandeCity", 39, 71)
                    step("L", "Sea417", 0, 2, "volta")
                else:
                    step("inicio", "EverGrandeCity", 38, 71)
                    step("N", "EverGrandeCity", 38, 70, "pe", False)
            finally:
                f.c.stop()
            (folder / (stage + ".json")).write_text(json.dumps(log))
            print(ed, stage, len(log["passos"]), flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), *map(Path, sys.argv[4:]))
