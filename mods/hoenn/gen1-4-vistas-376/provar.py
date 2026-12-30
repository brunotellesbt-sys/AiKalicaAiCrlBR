"""Travessias reais e reabertura das baterias no mGBA."""

from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/stability"))
from run import Session, frame

CASES = {
    "Seven": ([94, 72, 22, 13], [94, 84, 7, 0]),
    "Rota12": ([90, 40, 9, 9], [90, 53, 0, 0]),
    "Birth": ([94, 95, 1, 25], [95, 11, 0, 0]),
}


def test(lib, root, out, ed, old):
    dest = out / ed / ("antes" if old else "depois")
    rom = root / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    report = {"rom": sha256(rom.read_bytes()).hexdigest(), "passos": []}
    for name, (a, before) in CASES.items():
        b = before[:] if old or name == "Seven" else [*before[:2], 8, 0]
        print(ed, dest.name, name, flush=True)
        with TemporaryDirectory() as tmp:
            s = Session(lib, rom, seed, Path(tmp), dest)
            try:

                def check(pos, label):
                    sample = s.verify(pos)
                    report["passos"].append([label, pos, sample["free"]])
                    frame(s.c).save(dest / (label + ".png"))

                def move(sequence, expected, suffix):
                    for direction in sequence:
                        s.move(direction)
                    check(expected, name + suffix)

                s.warp(a)
                check(a, name + "-norte")
                if not old and name != "Seven":
                    if name == "Birth":
                        move("OO", [96, 4, 16, 1], "-Sea509")
                        move("LL", a, "-canal")
                    else:
                        move("O", [90, 40, 8, 9], "-lateral")
                        move("L", a, "-canal")
                move("S", b, "-sul")
                s.save(b, dest / (name + ".sav"))
                check(b, name + "-continue")
                move("N", a, "-volta")
                if not old and name != "Seven":
                    west = [37, 30, 23, 57] if name == "Rota12" else [36, 58, 16, 6]
                    move("SSS" + "O" * 9, west, "-porto")
                    move("L" * 9 + "NN", b, "-retorno")
                    if name == "Birth":
                        move("S" * 8, [95, 26, 25, 0], "-Cave06")
                        move("N" * 8, b, "-retorno-caverna")
            finally:
                s.c.stop()
        if not old:
            with TemporaryDirectory() as tmp:
                battery = dest.parent / "antes" / (name + ".sav")
                s = Session(lib, rom, battery, Path(tmp), dest)
                try:
                    s.frames(100, 0)
                    check(b, name + "-migrado")
                    s.save(b, dest / (name + "-migrado.sav"))
                    move("N", a, "-volta-migrado")
                finally:
                    s.c.stop()
    (dest / "resultado.json").write_text(json.dumps(report, indent=2) + "\n")


def saved_positions(lib, base, final, out, ed):
    """O canto sul da caverna muda. O meio da faixa continua livre."""
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    for label, old, expected in [
        ("Cave06", [95, 11, 5, 7], [95, 11, 13, 7]),
        ("Canal", [90, 53, 3, 2], [90, 53, 3, 2]),
    ]:
        for folder, root, pos in [("antes", base, old), ("depois", final, expected)]:
            dest = out / ed / folder
            rom = root / f"Pokemon-Journey-Gen1-4-{ed}.gba"
            with TemporaryDirectory() as tmp:
                path = (
                    seed
                    if folder == "antes"
                    else dest.parent / "antes" / (label + ".sav")
                )
                s = Session(lib, rom, path, Path(tmp), dest)
                try:
                    if folder == "antes":
                        s.warp(pos)
                    else:
                        s.frames(100, 0)
                        s.verify(pos)
                    s.save(pos, dest / (label + ".sav"))
                    frame(s.c).save(dest / (label + ".png"))
                    if label == "Cave06":
                        s.move("S")
                        s.verify([95, 26, 30, 0])
                        s.move("N")
                        s.verify(pos)
                finally:
                    s.c.stop()


if __name__ == "__main__":
    lib, base, final, out = map(Path, sys.argv[1:5])
    for ed in sys.argv[5:] or ["Normal", "Hard"]:
        test(lib, base, out, ed, True)
        test(lib, final, out, ed, False)
        saved_positions(lib, base, final, out, ed)
