"""Verificar a 36, a 114, a passarela e os tapetes na bateria de 24 insígnias."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
travel = run_path(str(HERE.parent / "gen1-4-passagem-fallarbor/viajar.py"))
import travessias  # dependência de dock() no roteiro lunar
# O roteiro lunar e o editor têm arquivos campanha.py distintos.
sys.modules.pop("campanha", None)
from campo_decisoes import Session, frame, prepare, verify_114

NORTH = "U" + "L" * 10 + "U" * 15 + "R" * 83 + "U" * 25
VIEWS = {
    "sala": [96, 114, 8, 7],
    "quarto": [96, 115, 11, 7],
    "montanha": [95, 67, 6, 12],
    "oeste": [95, 67, 6, 19],
    "curva": [95, 72, 6, 1],
    "norte": [92, 2, 22, 6],
    "foz": [96, 7, 53, 8],
    "rio": [96, 7, 60, 9],
    "pedras": [96, 7, 5, 11],
}
# O segundo par é a posição esperada no Continue da ROM corrigida.
LEGACY = {
    "embaixo": ([37, 8, 9, 15], [37, 8, 8, 16], True),
    "pedestre": ([37, 8, 9, 15], [37, 8, 9, 15], False),
    "recife": ([95, 67, 7, 19], [95, 67, 6, 19], True),
    "margem": ([96, 7, 0, 11], [96, 7, 5, 11], True),
}


def compare(lib, before, rom, seed, tmp, out):
    for key, file in (("antes", before), ("depois", rom)):
        s = Session(lib, file, seed, tmp, out)
        try:
            for name, pos in VIEWS.items():
                prepare(s, pos, pos[:2] not in ([96, 114], [96, 115]))
                frame(s).save(out / f"{name}-{key}.png")
                if name in ("oeste", "norte"):
                    travel["chart"](s, file, out, f"{name}-{key}")
                    s.verify(pos)
            for x in range(5, 9):
                prepare(s, [37, 8, x, 16], True)
                s.move("N")
                s.frames(120, 0)
                s.verify([37, 8, x, 15], surf=key == "antes")
                if x == 8:
                    s.move("L")
                    s.verify([37, 8, 9, 15], surf=key == "antes")
                    frame(s).save(out / f"cais-{key}.png")
            if key == "depois":
                for x, direction in ((4, "L"), (12, "O")):
                    prepare(s, [37, 8, x, 15], True)
                    s.move(direction)
                    s.frames(120, 0)
                    s.verify([37, 8, 5 if x == 4 else 11, 15], surf=False)
        finally:
            s.c.stop()

    for name, (old, new, surf) in LEGACY.items():
        path = tmp / (name + ".sav")
        s = Session(lib, before, seed, tmp, out)
        try:
            if name == "embaixo":
                prepare(s, [37, 8, 8, 16], True)
                s.move("N")
                s.move("L")
            else:
                prepare(s, old, surf)
            s.verify(old, surf=surf)
            s.action = "save"
            s.g.save_continue(path)
            s.frames(90, 0)
            s.verify(old, surf=surf)
        finally:
            s.c.stop()
        s = Session(lib, rom, path, tmp, out)
        try:
            s.verify(new, surf=surf)
            frame(s).save(out / f"{name}-continue.png")
            s.move("O")
            s.verify([*new[:2], new[2] - 1, new[3]], surf=surf)
        finally:
            s.c.stop()


def prove(lib, base, folder, dest, ed):
    file = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    before, rom = base / file, folder / file
    out = dest / ed
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as temp:
        tmp = Path(temp)
        proof = dict(rom=sha256(rom.read_bytes()).hexdigest(),
                     base=sha256(before.read_bytes()).hexdigest())
        for name, route in (("norte", NORTH), ("sul", travel["SOUTH"])):
            proof[name] = travel["trip"](lib, rom, seed, tmp, out, name, route)
        proof["cais"] = travel["dock"](lib, rom, seed, tmp, out)
        compare(lib, before, rom, seed, tmp, out)
        proof["continue"] = LEGACY
        verify_114(lib, ed, folder, out / "gps")
        (out / "viagem.json").write_text(json.dumps(proof, separators=(",", ":")) + "\n")
    with ZipFile(dest / (ed + ".zip"), "w", ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(out.rglob("*")):
            if f.suffix in (".json", ".png"):
                z.write(f, f.relative_to(out))


if __name__ == "__main__":
    prove(*map(Path, sys.argv[1:5]), sys.argv[5])
