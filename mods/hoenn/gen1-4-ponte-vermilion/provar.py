"""Comparar a ponte no mGBA e retomar baterias de antes da correção."""

from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/stability"))
from campo_decisoes import Session, frame, ponte, prepare


def check(lib, base, dest, ed):
    with TemporaryDirectory() as work:
        tmp = Path(work)
        dest.mkdir(exist_ok=True, parents=True)
        old, new = tmp / "antes", tmp / "depois"
        seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
        rom = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        info = {tag: sha256((directory / rom).read_bytes()).hexdigest()
                for tag, directory in [("antes", base), ("depois", ROOT / "roms")]}
        s = Session(lib, base / rom, seed, tmp, old)
        try:
            prepare(s, [37, 5, 23, 33], False)
            frame(s).save(old / "ponte.png")
            for name, x in (("oeste", 16), ("leste", 37)):
                prepare(s, [37, 5, x, 32], True)
                s.move("S")
                s.verify([37, 5, x, 33])
                frame(s).save(old / f"{name}.png")
            for name, x in (("sob-ponte", 23), ("mar-leste", 34)):
                pos = [37, 5, x, 37]
                prepare(s, pos, True)
                info[name] = dict(origem=pos, antes=s.save(pos, old / f"{name}.sav"))
                frame(s).save(old / f"{name}.png")
        finally:
            s.c.stop()

        s = Session(lib, ROOT / "roms" / rom, seed, tmp, new)
        try:
            info["percurso"] = ponte(s, new)
            s.action = "save"
            s.g.save_continue(new / "cais.sav")
            s.action = "continue"
            s.frames(90, 0)
            s.verify([37, 5, 23, 34], surf=False)
            frame(s).save(new / "continue-cais.png")
        finally:
            s.c.stop()
        for name, x in (("sob-ponte", 19), ("mar-leste", 37)):
            s = Session(lib, ROOT / "roms" / rom, old / f"{name}.sav", tmp, new)
            try:
                target = [37, 5, x, 32]
                s.frames(100, 0)
                s.verify(target)
                frame(s).save(new / f"{name}.png")
                info[name].update(destino=target, depois=s.save(target, new / f"{name}.sav"))
                s.move("S")
                s.verify(target)
                s.move("N")
                s.verify([37, 5, x, 31])
                s.move("S")
                s.verify(target)
                if s.allocation_errors:
                    raise ValueError(s.allocation_errors)
            finally:
                s.c.stop()
        with ZipFile(dest / f"{ed}.zip", "w", ZIP_DEFLATED) as z:
            z.writestr("campo.json", json.dumps(info, indent=2) + "\n")
            for directory in (old, new):
                for f in sorted(directory.iterdir()):
                    z.write(f, f.relative_to(tmp))
                (dest / f"{ed}-{directory.name}.png").write_bytes((directory / "ponte.png").read_bytes())
        print(ed, info["percurso"], flush=True)


if __name__ == "__main__":
    for edition in ("Normal", "Hard"):
        check(*map(Path, sys.argv[1:4]), edition)
