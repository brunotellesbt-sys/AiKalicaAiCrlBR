"""Reproduzir os bloqueios do #403 e verificar travessias reais no mGBA."""

from hashlib import sha256
from pathlib import Path
import json
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [
    str(ROOT / "tools" / name) for name in ("stability", "hoenn", "porymap")
]
from run import Session, frame
from habitats_385 import prepare
from validate_atlas_approved_routes import capture_atlas

SYM = {
    "gMain": 0x030067D4,
    "sNumStartMenuActions": 0x0203AEAE,
    "sCurrentStartMenuActions": 0x0203AEA0,
    "sStartMenuItems": 0x09091950,
    "StartMenuWorldMapCallback": 0x0821E0E8,
    "sStartMenuCursorPos": 0x0203AE9C,
    "CB2_JourneyWorldMap": 0x0817AAC4,
    "sJourneyWorldMap": 0x02009A78,
}

CASES = {
    "norte": ([37, 24, 8, 39], "S", [37, 5, 20, 0]),
    "oeste": ([37, 5, 16, 32], "S", [37, 5, 16, 33]),
    "barco": ([37, 5, 36, 32], "S", [37, 5, 36, 33]),
    "leste129": ([0, 44, 78, 33], "L", [0, 44, 79, 33]),
    "sul129": ([0, 44, 51, 38], "S", [0, 44, 51, 39]),
}
INVERSE = str.maketrans("NOLS", "SLON")


def verify(lib, folder, out, edition, after):
    phase = "depois" if after else "antes"
    path = out / edition / phase
    path.mkdir(parents=True, exist_ok=True)
    rom = folder / f"Pokemon-Journey-Gen1-4-{edition}.gba"
    seed = (
        ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{edition.lower()}-24-insignias.sav"
    )
    report = dict(
        rom=sha256(rom.read_bytes()).hexdigest(), atlas={}, testes={}, bateria={}
    )
    with TemporaryDirectory() as folder:
        tmp = Path(folder)
        s = Session(lib, rom, seed, tmp, tmp)

        def photo(name):
            frame(s).save(path / (name + ".png"))

        def window():
            # Coordenadas do canto já incluem o deslocamento de sete casas.
            width = s.read32(0x03002610)
            data = s.read32(0x03002618)
            assert data == 0x02001ACC
            x, y = s.position()[-2:]
            return [
                s.read16(data + 2 * (width * (y + j) + x + i))
                for j in range(14)
                for i in range(15)
            ]

        def atlas(name, pos):
            def screen(zoom):
                addr = s.read32(SYM["sJourneyWorldMap"])
                gps = [s.read8(addr + i) for i in (2060, 2061)]
                report["atlas"][name + "-" + zoom] = gps
                photo(name + "-" + zoom)

            capture_atlas(
                dict(
                    lib=s.c,
                    s=SYM,
                    press=lambda k: s.g.press(k, 2, 40),
                    step=lambda n: s.c.frames(n, 0),
                    picture=screen,
                )
            )
            s.g.press(2, 2, 200)
            s.g.press(2, 2, 90)
            s.verify(pos)

        def walk(name, steps, end, land=False):
            positions = [s.position()]
            for i, key in enumerate(steps):
                s.move(key)
                # O PokéNav pode tocar durante o percurso. Só dispensar a mensagem.
                for _ in range(20):
                    if s.g.unlocked():
                        break
                    s.g.press(2, 3, 70)
                actual = s.position()
                if positions[-1] == actual or not s.g.unlocked():
                    raise ValueError((name, i, key, positions[-1], actual))
                s.verify(actual, surf=not (land and i == len(steps) - 1))
                positions.append(actual)
                if actual[:2] != positions[-2][:2]:
                    photo(f"{name}-{i + 1}")
            s.verify(end, surf=not land)
            report["testes"][name] = dict(comandos=steps, percurso=positions)
            photo(name)
            return positions

        def both(name, start, steps, end):
            prepare(s, start, True)
            photo(name + "-inicio")
            forward = walk(name, steps, end)
            backward = walk(name + "-volta", steps[::-1].translate(INVERSE), start)
            assert forward == backward[::-1], name
            return forward

        try:
            for name, (start, key, end) in CASES.items():
                prepare(s, start, True)
                photo(name)
                if name in ("oeste", "sul129"):
                    atlas(name, start)
                s.move(key)
                s.verify(end if after else start)
                report["testes"][name] = dict(
                    comandos=key, percurso=[start, s.position()]
                )
                photo(name + "-passo")
            if after:
                both("rota6", [37, 24, 8, 39], "S", [37, 5, 20, 0])
                walk("terra6", "NN", [37, 24, 8, 37], True)
                steps = (
                    "L" * 5
                    + "S" * 10
                    + "L" * 12
                    + "S" * 7
                    + "L" * 18
                    + "N" * 5
                    + "L" * 5
                    + "N" * 6
                    + "L"
                    + "N" * 5
                    + "L" * 8
                )
                route = both("cais", [96, 9, 51, 61], steps, [37, 29, 0, 12])
                assert [37, 5, 16, 38] in route and [37, 5, 34, 38] in route
                prepare(s, [37, 5, 47, 22], True)
                walk("terra11", "LNN", [37, 29, 0, 10], True)
                route = both(
                    "curva",
                    [0, 44, 78, 33],
                    "L" * 5 + "S" * 24 + "O" * 32 + "N" * 6,
                    [0, 44, 51, 38],
                )
                assert [94, 25, 0, 9] in route and [94, 62, 4, 0] in route
                both("braço-oeste", [94, 25, 0, 19], "O", [94, 52, 0, 4])
                both("braço-sul", [94, 62, 36, 7], "S", [94, 74, 3, 0])
                both("braço-leste", [94, 62, 40, 5], "L", [94, 67, 0, 3])
                # Cada faixa cruza por comando e volta pelo caminho inverso.
                report["faixas"] = {}
                for name, count, key, source, dest in (
                    ("norte", 9, "S", [37, 24, 0, 39], [37, 5, 12, 0]),
                    ("leste", 6, "L", [0, 44, 79, 31], [94, 25, 0, 7]),
                    ("sul", 31, "S", [0, 44, 48, 39], [94, 62, 1, 0]),
                    ("curva", 6, "S", [94, 25, 1, 28], [94, 62, 34, 0]),
                ):
                    rows = []
                    for i in range(count):
                        a, b = source[:], dest[:]
                        axis = 2 if key == "S" else 3
                        a[axis] += i
                        b[axis] += i
                        prepare(s, a, True)
                        s.move(key)
                        s.verify(b)
                        s.move(key.translate(INVERSE))
                        s.verify(a)
                        rows.append([a, b, a])
                    report["faixas"][name] = rows
                for name, pos in [
                    ("oeste", [37, 5, 16, 32]),
                    ("barco", [37, 5, 36, 32]),
                    ("cais", [37, 5, 23, 38]),
                    ("norte", [37, 5, 20, 0]),
                    ("sul", [0, 44, 51, 39]),
                    ("junção", [94, 25, 0, 9]),
                    ("leste", [0, 44, 79, 33]),
                    ("curva", [94, 62, 35, 5]),
                ]:
                    prepare(s, pos, True)
                    before = window()
                    digest = s.save(pos, tmp / "bateria.sav")
                    assert before == window(), name
                    step, target = {
                        "oeste": ("S", [37, 5, 16, 33]),
                        "barco": ("S", [37, 5, 36, 33]),
                        "cais": ("O", [37, 5, 22, 38]),
                        "norte": ("N", [37, 24, 8, 39]),
                        "sul": ("S", [94, 62, 4, 0]),
                        "junção": ("O", [0, 44, 79, 33]),
                        "leste": ("L", [94, 25, 0, 9]),
                        "curva": ("N", [94, 62, 35, 4]),
                    }[name]
                    report["bateria"][name] = dict(
                        posicao=s.position(),
                        sha256=digest,
                        celulas=len(before),
                        passo=step,
                        destino=target,
                    )
                    photo("continue-" + name)
                    s.move(step)
                    s.verify(target)
                    s.move(step.translate(INVERSE))
                    s.verify(pos)
            report["erros_de_alocacao"] = s.allocation_errors
            (path / "campo.json").write_text(
                json.dumps(report, ensure_ascii=False, indent=2) + "\n"
            )
            print(edition, phase, report["atlas"], len(report["testes"]), flush=True)
        finally:
            s.c.stop()


if __name__ == "__main__":
    lib, base, new, out = map(Path, sys.argv[1:5])
    for edition in sys.argv[5:] or ("Normal", "Hard"):
        for after, folder in enumerate((base, new)):
            verify(lib, folder, out, edition, after)
        with ZipFile(out / (edition + ".zip"), "w", ZIP_DEFLATED) as z:
            for item in sorted((out / edition).glob("*/*")):
                z.write(item, item.relative_to(out / edition))
