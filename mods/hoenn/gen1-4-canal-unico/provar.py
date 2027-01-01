"""Gravar no #401 e retomar na entrega, inclusive após salvar de novo."""

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/stability"))
from campo_decisoes import INVERSE, Session, frame, prepare, verify

CASES = {
    "leste": ([0, 44, 79, 33], [0, 44, 78, 33], "O"),
    "sul": ([0, 44, 51, 39], [0, 44, 51, 38], "N"),
    "ponta": ([0, 44, 78, 39], [0, 44, 78, 38], "N"),
    "juncao": ([94, 25, 0, 9], [94, 25, 1, 9], "L"),
    "centro": ([94, 62, 20, 4], [94, 62, 6, 4], "O"),
    "curva": ([94, 62, 35, 5], [94, 62, 2, 5], "L"),
    "borda": ([94, 62, 7, 1], [94, 62, 6, 1], "O"),
    "normal": ([94, 62, 4, 4], [94, 62, 4, 4], "L"),
    "cais": ([37, 5, 23, 38], [37, 5, 23, 38], "O"),
}


def view(s):
    w = s.read32(0x03002610)
    base = s.read32(0x03002618)
    x, y = s.position()[2:]
    return [s.read16(base + 2 * ((y + j) * w + x + i)) for j in range(14) for i in range(15)]


def check(lib, base, out, ed):
    before, after = out / ed / "antes", out / ed / "depois"
    verify(lib, ed, base, before, historic=True)
    verify(lib, ed, ROOT / "roms", after)
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    filename = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    report = {}
    with TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        old = Session(lib, base / filename, seed, tmp, tmp)
        try:
            for name, (start, target, key) in CASES.items():
                prepare(old, start, True)
                frame(old).save(before / f"continue-{name}.png")
                digest = old.save(start, before / f"{name}.sav")
                report[name] = dict(origem=start, antes=digest)
        finally:
            old.c.stop()
        for name, (start, target, key) in CASES.items():
            s = Session(lib, ROOT / "roms" / filename, before / f"{name}.sav", tmp, tmp)
            try:
                s.frames(100, 0)
                s.verify(target)
                camera = view(s)
                frame(s).save(after / f"continue-{name}.png")
                digest = s.save(target, after / f"{name}.sav")
                assert view(s) == camera, name
                s.move(key)
                assert s.position() != target
                s.verify(s.position())
                s.move(key.translate(INVERSE))
                s.verify(target)
                assert not s.allocation_errors
                report[name].update(destino=target, depois=digest, camera=len(camera), passo=key)
                print(ed, name, start, target, flush=True)
            finally:
                s.c.stop()
    (after / "baterias.json").write_text(json.dumps(report, indent=2) + "\n")
    with ZipFile(out / f"{ed}.zip", "w", ZIP_DEFLATED) as z:
        for f in sorted((out / ed).glob("*/*")):
            z.write(f, f.relative_to(out / ed))


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:4]), sys.argv[4])
