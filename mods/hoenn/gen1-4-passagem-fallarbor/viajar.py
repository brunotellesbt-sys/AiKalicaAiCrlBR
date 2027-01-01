"""Percursos de Surf, câmeras e baterias reais. Executar da raiz, com a ponte mGBA."""

import json
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[3]
IA3 = ROOT / "Aqui/provas-gen1-4/ia3"
sys.path[:0] = [
    str(ROOT / "tools/stability"),
    str(IA3 / "rota114"),
    str(IA3 / "campanha-lunar"),
]
from costa import Coast
from run import Session, frame
from surf import Campaign
from test_gen1_4_retornos_376 import verify_pair
from validate_atlas_approved_routes import capture_atlas

LEGACY = {
    "rocha": ((96, 7, 5, 11), (96, 7, 5, 11)),
    "foz": ((96, 7, 62, 9), (96, 7, 62, 9)),
    "canal": ((96, 8, 3, 30), (96, 8, 3, 30)),
    "sul": ((92, 69, 3, 0), (92, 69, 3, 0)),
    "cais": ((91, 60, 2, 1), (91, 60, 2, 2)),
    "enseada": ((93, 93, 30, 26), (93, 93, 30, 26)),
}


def migrate(lib, before, rom, seed, tmp, out):
    for name, (old, new) in LEGACY.items():
        print(name, flush=True)
        path = out / (name + "-antes.sav")
        s = Session(lib, before, seed, tmp, out)
        try:
            s.warp(list(old))
            frame(s).save(out / (name + "-antes.png"))
            s.save(list(old), path)
        finally:
            s.c.stop()
        s = Session(lib, rom, path, tmp, out)
        try:
            target = out / (name + "-depois.sav")
            frame(s).save(out / (name + "-depois.png"))
            s.verify(list(new))
            s.save(list(new), target)
            verify_pair(path.read_bytes(), target.read_bytes(), old, new)
            frame(s).save(out / (name + "-retorno.png"))
            s.move("O")
            s.verify([*new[:2], new[2] - 1, new[3]])
        finally:
            s.c.stop()


def chart(s, rom, out, name):
    data = Campaign(rom).symbols()
    markers = {}

    def snap(label):
        addr = s.read32(data["sJourneyWorldMap"][0])
        markers[label] = [s.read8(addr + i) for i in range(2060, 2065)]
        frame(s).save(out / f"{name}-{label}.png")

    capture_atlas(
        {
            "lib": s,
            "s": {k: v[0] for k, v in data.items()},
            "press": s.g.press,
            "step": lambda n: s.frames(n, 0),
            "picture": snap,
        }
    )
    s.g.press(2, wait=200)
    s.g.press(2, wait=90)
    return markers


NORTH = "U" + "L" * 58 + "D" * 3 + "L" * 12 + "U" * 43 + "R" * 160 + "U" * 25
SOUTH = (
    "L" * 5
    + "U"
    + "L" * 19
    + "DD"
    + "L" * 5
    + "D" * 5
    + "L" * 24
    + "D" * 9
    + "RRD"
    + "R" * 4
    + "DR"
    + "D" * 9
    + "R"
    + "D" * 32
    + "R" * 10
)


def trip(lib, rom, seed, tmp, out, name, route):
    s = Session(lib, rom, seed, tmp, out)
    c = Coast(rom.read_bytes())
    path = []
    markers = {}
    pos = 0, 29, 0, 17
    try:
        s.warp(list(pos))
        # Só a preparação da bateria, antes do primeiro movimento.
        # Repel para a ida e a volta. Nadador 1533 já enfrentado.
        s.write16(s.read32(0x030052CC) + 0x2198 + 2 * 0x21, 900)
        flag = 0x500 + 1533
        a = s.read32(0x030052CC) + 0x1E30 + flag // 8
        s.write8(a, s.read8(a) | 1 << (flag % 8))
        path.append(s.verify(list(pos)))
        for i, t in enumerate(
            route + route[::-1].translate(str.maketrans("UDLR", "DURL")), 1
        ):
            new = c.step(pos, t)
            s.move({"U": "N", "D": "S", "L": "O", "R": "L"}[t])
            if not s.g.unlocked():
                s.frames(144, 0)
            # Deixar terminar chamadas do PokéNav durante o trajeto.
            for _ in range(25):
                if s.g.unlocked():
                    break
                s.g.press(2, 3, 60)
            path.append(s.verify(list(new)))
            if new[:2] != pos[:2]:
                print(i, new, flush=True)
                frame(s).save(out / f"{name}-{i}.png")
            if i in ((3, 62, 67, 68, 95) if name == "norte" else (85, 117)):
                markers[i] = chart(s, rom, out, f"{name}-{i}")
                print(markers[i], flush=True)
                s.verify(list(new))
            if i in (68 if name == "norte" else 117, len(route), 2 * len(route)):
                s.save(list(new), out / f"{name}-{i}.sav")
            pos = new
    except Exception:
        frame(s).save(out / "erro.png")
        raise
    finally:
        s.c.stop()
    return {"steps": path, "atlas": markers}


def views(lib, rom, seed, tmp, out, suffix):
    s = Session(lib, rom, seed, tmp, out)
    moves = [
        ("porto", [37, 8, 10, 19], "S"),
        ("lateral", [91, 82, 7, 1], "L"),
        ("dupla", [93, 93, 30, 26], ""),
        ("quina104", [0, 19, 1, 65], ""),
        ("acesso104", [0, 19, 2, 44], ""),
        ("divisa105", [0, 19, 2, 79], "S"),
        ("alto105", [0, 20, 1, 33], ""),
        ("entrada105", [0, 20, 0, 40], "O"),
        ("baixo105", [0, 20, 2, 53], ""),
        ("curva114", [96, 7, 18, 26], ""),
        ("ponta114", [96, 7, 7, 24], ""),
        ("canal114", [96, 8, 3, 30], "S"),
        ("entrada115", [0, 30, 0, 35], "O"),
        ("margem115", [0, 30, 0, 40], ""),
        ("baixo115", [0, 30, 0, 47], ""),
        ("canto115", [92, 69, 7, 6], ""),
    ]
    if suffix == "final":
        moves += [
            ("praia", [0, 19, 0, 47], "O"),
            ("estreito", [0, 19, 0, 58], "S"),
            ("oeste", [96, 7, 0, 11], "O"),
            ("margem", [95, 67, 6, 31], "S"),
            ("ilha", [94, 16, 20, 6], "S"),
            ("curva", [93, 93, 30, 31], "S"),
            ("canto", [0, 19, 1, 65], "S"),
        ]
    report = {}
    try:
        c = Coast(rom.read_bytes())
        for name, start, action in moves:
            s.warp(start)
            tag = name + "-" + suffix
            report[name] = [start]
            frame(s).save(out / (tag + ".png"))
            if action:
                end = c.step(tuple(start), {"L": "R", "O": "L", "S": "D"}[action])
                s.move(action)
                s.frames(140, 0)
                s.verify(list(end))
                frame(s).save(out / (tag + "-passo.png"))
                s.move({"S": "N", "L": "O", "O": "L"}[action])
                s.verify(start)
                report[name] += [end, start]
    finally:
        s.c.stop()
    return report


def dock(lib, rom, seed, tmp, out):
    from travessias import teach

    s = Session(lib, rom, seed, tmp, out)
    log = []
    try:
        s.warp([37, 8, 10, 19])
        # Só nesta bateria descartável, equipar Surf para o embarque.
        teach(s, False)
        for i, button in enumerate("NNNSSAAA"):
            if button == "A":
                s.g.press(1, 3, 82)
            else:
                s.move(button)
            s.frames(45, 0)
            log.append([button, *s.position(), s.g.unlocked(), s.sample()["surf"]])
            frame(s).save(out / f"pier-{i}.png")
            if i in (1, 2, 3):
                s.verify([37, 8, 10, 16 if i == 2 else 17], surf=False)
        s.verify([37, 8, 10, 18])
    finally:
        s.c.stop()
    return log


def main(lib, base, folder, ed, dest):
    file = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    before, rom = base / file, folder / file
    out = dest / ed
    out.mkdir(parents=True)
    with TemporaryDirectory() as temp:
        tmp = Path(temp)
        proof = {
            name: trip(lib, rom, seed, tmp, out, name, route)
            for name, route in (("norte", NORTH), ("sul", SOUTH))
        }
        proof["rom_sha256"] = sha256(rom.read_bytes()).hexdigest()
        proof["parent_sha256"] = sha256(before.read_bytes()).hexdigest()
        for f, key in ((before, "base"), (rom, "final")):
            proof[key] = views(lib, f, seed, tmp, out, key)
        proof["pier"] = dock(lib, rom, seed, tmp, out)
        (out / "viagem.json").write_text(
            json.dumps(proof, separators=(",", ":")) + "\n"
        )
        migrate(lib, before, rom, seed, tmp, out)
    with ZipFile(dest / (ed + ".zip"), "w", ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(out.iterdir()):
            z.write(f, f.name)


if __name__ == "__main__":
    lib, base, roms, ed, dest = sys.argv[1:]
    main(Path(lib), Path(base), Path(roms), ed, Path(dest))
