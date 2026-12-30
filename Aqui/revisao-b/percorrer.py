"""Cruzar os antigos patamares, salvar no outro lado e refazer os passos no mGBA."""
import csv
import ctypes
from hashlib import sha256
import json
import re
from pathlib import Path
from runpy import run_path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / "mods/hoenn/gen1-4-fire-emerald"
sys.path.insert(0, str(BASE))
Run = run_path(str(BASE / "provar.py"))["FireRun"]
# ID do percurso, mapa, coordenada de origem, passos e par do levantamento #280.
TESTS = [
    ("104", (0, 19), (29, 51), "OO", (1712, 1530)),
    ("15", (37, 33), (71, 8), "SS", (377, 664)),
    ("shoal", (24, 49), (19, 3), "SS", (68, 170)),
    ("frontier", (26, 14), (28, 8), "SS", (532, 360)),
    ("meteor-a", (24, 1), (19, 4), "S" * 11, (68, 469)),
    ("meteor-b", (24, 1), (14, 4), "S" * 12, (68, 488)),
    ("meteor-c", (24, 1), (13, 17), "SS", (488, 469)),
    ("granite-1", (24, 7), (12, 10), "LLLL", (138, 272)),
    ("granite-2", (24, 9), (11, 4), "OO", (43, 33)),
    ("0-27-1846-1108", (0, 27), (9, 50), "LLLLLLLLL", (1846, 1108)),
    ("4-1-158-153", (4, 1), (6, 14), "SS", (158, 153)),
    ("4-1-165-161", (4, 1), (11, 12), "SS", (165, 161)),
    ("4-2-107-110", (4, 2), (5, 10), "SS", (107, 110)),
    ("4-2-102-110", (4, 2), (0, 11), "SS", (102, 110)),
    ("4-2-112-197", (4, 2), (10, 9), "SS", (112, 197)),
    ("4-2-112-201", (4, 2), (10, 9), "SSSSSSS", (112, 201)),
    ("4-2-116-201", (4, 2), (14, 9), "SS", (116, 201)),
    ("4-2-197-201", (4, 2), (10, 14), "SS", (197, 201)),
    ("24-31-31-261", (24, 31), (9, 12), "SS", (31, 261)),
    ("24-31-22-31", (24, 31), (5, 3), "SSLLLLLL", (22, 31)),
    ("24-31-22-261", (24, 31), (5, 3), "SS" + "L" * 8 + "S" * 9, (22, 261)),
    ("24-86-797-158", (24, 86), (20, 23), "SS", (797, 158)),
    ("26-2-19-7", (26, 2), (23, 1), "SLLSSLSLSSSLLSSSSSSSSSSSSSSOSSOOOOOOOOOSSSSS", (19, 7)),
    ("26-2-19-139", (26, 2), (19, 1), "SS", (19, 139)),
    ("26-2-139-7", (26, 2), (15, 25), "OO", (139, 7)),
    ("35-97-355-1188", (35, 97), (26, 25), "SS", (355, 1188)),
    ("35-103-129-28", (35, 103), (20, 6), "SS", (129, 28)),
    ("35-111-123-67", (35, 111), (2, 12), "SS", (123, 67)),
    ("35-111-231-67", (35, 111), (11, 11), "OO", (231, 67)),
    ("35-111-311-67", (35, 111), (11, 15), "OO", (311, 67)),
    ("35-115-76-19", (35, 115), (12, 4), "OO", (76, 19)),
    ("37-3-22-1796", (37, 3), (20, 35), "SS", (22, 1796)),
    ("37-3-26-22", (37, 3), (26, 0), "SS", (26, 22)),
    ("37-3-26-1796", (37, 3), (26, 0), "SSSSSSSSSSSSSSSSSSSSSSLLLLLLLNLLLLNNLLSSSSSSSSSSSSSSOOOOOOOOOOOOSSSS", (26, 1796)),
    ("37-22-302-259", (37, 22), (71, 3), "OO", (302, 259)),
    ("37-22-302-1170", (37, 22), (90, 4), "SSSSSS", (302, 1170)),
    ("37-22-259-1170", (37, 22), (75, 9), "SS", (259, 1170)),
    ("37-23-20-15", (37, 23), (20, 3), "SSSSSSSSSSSSSSSSSSSSSSSSS", (20, 15)),
    ("37-23-20-980", (37, 23), (20, 3), "SSSSSSSSSSSSSSSSS", (20, 980)),
    ("37-23-980-15", (37, 23), (20, 26), "SS", (980, 15)),
    ("37-28-865-761", (37, 28), (1, 39), "SS", (865, 761)),
    ("37-43-90-76", (37, 43), (18, 3), "OO", (90, 76)),
]
DIRECTIONS = {"O": (32, -1, 0), "L": (16, 1, 0), "N": (64, 0, -1), "S": (128, 0, 1)}


def positions():
    """Só os trechos do #274 ausentes dos percursos já medidos."""
    covered = set()
    for _, key, start, route, _ in TESTS:
        path = [start]
        for direction in route:
            _, dx, dy = DIRECTIONS[direction]
            x, y = path[-1]
            path.append((x+dx, y+dy))
        for i in range(len(path)-2):
            covered.add((key, path[i], path[i+2]))
            covered.add((key, path[i+2], path[i]))
    source = HERE.parent / "provas-gen1-4/ia4/desniveis/retornos/rotas.tsv"
    with source.open(encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            g, n, x, y = map(int, re.findall(r"\d+", row["origem"]))
            _, _, cx, cy = map(int, re.findall(r"\d+", row["ponto"]))
            if ((g, n), (x, y), (2*cx-x, 2*cy-y)) in covered:
                continue
            letter, = [k for k, (_, dx, dy) in DIRECTIONS.items() if (x+dx, y+dy) == (cx, cy)]
            yield row["ponto"], (g, n), (x, y), letter * 2, None


def run(lib, ed, output, cases):
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    rom = ROOT / f"roms/Pokemon-Journey-Gen1-4-{ed}.gba"
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    log = {"edicao": ed, "rom": sha256(rom.read_bytes()).hexdigest(),
           "bateria": sha256(seed.read_bytes()).hexdigest(), "testes": {}}

    def photo(stage):
        data = ctypes.string_at(c.image(), 240 * 160 * 4)
        Image.frombytes("RGBA", (240, 160), data).convert("RGB").save(folder / f"{name}-{stage}.png")

    def walk(route):
        for letter in route:
            key, dx, dy = DIRECTIONS[letter]
            x, y = g.position()
            for _ in range(4):
                g.press(key, 7, 40)
                if not g.unlocked():
                    c.frames(170, 0)
                if g.position() != (x, y) or not g.unlocked():
                    break
            if not (g.unlocked() and g.location() == room and g.position() == (x+dx, y+dy)):
                photo("erro")
                raise AssertionError((ed, name, (x, y), letter, g.location(), g.position()))
            record["passos"].append(g.position())

    output.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        g = Run(c, rom, seed, folder, 0x081A7A31)
        try:
            for name, room, start, route, pair in cases:
                # Posicionar só no início do caso. Repelente na cópia de teste.
                # Em Sevii a apresentação da área pode durar mais que
                # os 210 quadros que o utilitário original espera.
                try:
                    g.warp(room, *start)
                except AssertionError:
                    c.frames(300, 0)
                    if g.location() != room or g.position() != start or not g.unlocked():
                        raise
                c.frames(90, 0)
                c.write16(c.read32(0x030052CC) + 0x2198 + 2*0x21, 500)
                record = {"mapa": room, "par": pair, "ida": route, "passos": [start]}
                log["testes"][name] = record
                photo("inicio")
                walk(route)
                photo("outro-lado")
                if pair is not None:
                    record["save"] = g.save_continue(folder / f"{name}.sav")
                    record["continue"] = g.position()
                    assert g.location() == room and g.position() == record["passos"][-1]
                    photo("continue")
                walk(route[::-1].translate(str.maketrans("OLNS", "LOSN")))
                assert g.position() == start
                photo("volta")
                print(ed, name, start, record["passos"][len(route)], g.position(), flush=True)
        except Exception:
            photo("erro")
            (output / f"{ed}-erro.png").write_bytes((folder / f"{name}-erro.png").read_bytes())
            raise
        finally:
            c.stop()
        with ZipFile(output / f"{ed}.zip", "w", ZIP_DEFLATED) as z:
            for f in sorted(folder.iterdir()):
                if f.name != "loaded.sav":
                    z.write(f, f.name)
            z.writestr("resultado.json", json.dumps(log, indent=2) + "\n")


def merge(paths, out, ed):
    out.mkdir(parents=True, exist_ok=True)
    combined = None
    with ZipFile(out / f"{ed}.zip", "w", ZIP_DEFLATED) as z:
        for path in paths:
            with ZipFile(path) as part:
                info = json.loads(part.read("resultado.json"))
                cases = info.pop("testes")
                if combined is None:
                    combined = info
                    results = {}
                assert combined == info and not results.keys() & cases.keys()
                results.update(cases)
                for name in part.namelist():
                    if name != "resultado.json":
                        z.writestr(name, part.read(name))
        assert set(results) == {case[0] for case in [*TESTS, *positions()]}
        combined["testes"] = results
        z.writestr("resultado.json", json.dumps(combined, indent=2) + "\n")


if __name__ == "__main__":
    lib, ed, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    with TemporaryDirectory() as tmp:
        temp = Path(tmp)
        # Os nove pares do #280 compartilham uma partida. Os demais
        # começam individualmente com a mesma bateria de 24 insígnias.
        groups = [TESTS[:9]] + [[case] for case in TESTS[9:]]
        groups.extend([case] for case in positions())
        for index, cases in enumerate(groups):
            run(lib, ed, temp / str(index), cases)
        merge([temp / str(i) / f"{ed}.zip" for i in range(len(groups))], out, ed)
