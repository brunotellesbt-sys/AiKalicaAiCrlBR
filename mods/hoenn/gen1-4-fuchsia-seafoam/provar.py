"""Controles do mGBA desde a antiga barreira e da junção ao sul de Seafoam."""

from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/stability"))
from campo_decisoes import Session, frame, prepare, capture_atlas, INVERSE, SYM

NORTH = [91, 12, 3, 1]
ISLAND = [91, 53, 19, 3]
PIER = "N" * 8 + "O" * 8 + "N" * 32 + "LLLL" + "N" * 5 + "OOO"


def verify(lib, edition, source, out, before):
    rom = source / f"Pokemon-Journey-Gen1-4-{edition}.gba"
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{edition.lower()}-24-insignias.sav"
    out.mkdir(parents=True, exist_ok=True)
    report = dict(rom=sha256(rom.read_bytes()).hexdigest(), paths={}, gps={}, save={})
    with TemporaryDirectory() as tmp:
        s = Session(lib, rom, seed, Path(tmp), out)

        def photo(label):
            frame(s).save(out / (label + ".png"))

        def gps(name, expected):
            pos = s.position()
            surf = s.sample(True)["surf"]

            def snap(zoom):
                p = s.read32(SYM["sJourneyWorldMap"])
                pin = [s.read8(p + i) for i in (2060, 2061)]
                report["gps"][name + "-" + zoom] = [pos, pin]
                photo(name + "-" + zoom)
                if expected and pin != expected:
                    raise ValueError((name, pos, pin, expected))

            capture_atlas(dict(lib=s.c, s=SYM, press=s.g.press,
                               step=lambda n: s.frames(n, 0), picture=snap))
            s.g.press(2, wait=200)
            s.g.press(2, wait=90)
            s.verify(pos, surf=surf)

        def walk(label, keys, target, surf=True, door=False):
            path = [s.position()]
            for i, key in enumerate(keys):
                if key == "A":
                    # Voltar a usar Surf a partir da praia ou do tablado.
                    for _ in range(3):
                        s.g.press(1, 3, 90)
                    s.c.frames(210, 0)
                else:
                    s.move(key)
                if door or not s.g.unlocked():
                    s.c.frames(430, 0)
                for _ in range(12):
                    if s.g.unlocked():
                        break
                    s.g.press(2, 3, 70)
                pos = s.position()
                if pos == path[-1] or not s.g.unlocked():
                    raise ValueError((edition, label, i, key, path[-1], pos))
                if pos[:2] != path[-1][:2]:
                    photo(f"{label}-{i + 1}")
                path.append(pos)
            s.verify(target, surf=surf)
            report["paths"][label] = dict(keys=keys, path=path)
            photo(label)
            return path

        def both(name, start, steps, end):
            prepare(s, start, True)
            path = walk(name, steps, end)
            rev = walk(name + "-volta", steps[::-1].translate(INVERSE), start)
            assert rev == path[::-1]

        try:
            for name, pos, pin in (
                ("porto", [37, 37, 4, 20], [68, 58]),
                ("lateral", [37, 37, 23, 42], [72, 60]),
                ("desvio", [37, 38, 119, 7], [67, 61]),
                ("norte", NORTH, [68, 60]),
                ("ilha", ISLAND, [50, 61]),
            ):
                prepare(s, pos, True)
                photo(name)
                gps(name, None if before else pin)
                if before and name in ("norte", "ilha"):
                    for _ in range(pos[3]):
                        s.move("N")
                    blocked = pos[:3] + [1]
                    s.verify(blocked)
                    photo(name + "-bloqueio")
                    report["paths"][name] = dict(blocked=blocked)

            if not before:
                for x in range(6):
                    both(f"19-{x}", [91, 12, x + 1, 1], "NNNN", [37, 37, x + 9, 57])
                    both(f"20-{x}", [91, 53, x + 17, 1], "NNNN", [37, 38, x + 58, 17])
                both("leste", [37, 37, 22, 42], "L" * 6, [91, 41, 4, 3])
                both("oeste", [37, 37, 1, 22], "O" * 6, [91, 19, 23, 13])
                both("original", [37, 37, 2, 45], "O" * 6, [37, 38, 116, 5])
                both("canal", NORTH, "S" * 29 + "O" * 144 + "N" * 3, ISLAND)
                print(edition, "canal e divisas", flush=True)

                prepare(s, NORTH, True)
                ida = walk("tablado", PIER, [37, 37, 4, 16], False)
                walk("terminal", "N", [76, 46, 11, 14], False, True)
                gps("interior", [68, 58])
                walk("saida", "S", [37, 37, 4, 16], False, True)
                keys = PIER[::-1].translate(INVERSE)
                volta = walk("retorno", keys[:5] + "A" + keys[6:], NORTH)
                assert volta == ida[::-1]
                print(edition, "porto", flush=True)

                prepare(s, ISLAND, True)
                ida = walk("areia", "N" * 14, [37, 38, 60, 9], False)
                gps("praia", [50, 60])
                walk("caverna", "N", [35, 83, 6, 21], False, True)
                gps("seafoam", [51, 60])
                walk("praia-oeste", "S", [37, 38, 60, 9], False, True)
                volta = walk("retomar", "SSA" + "S" * 11, ISLAND)
                assert volta == ida[::-1]
                prepare(s, [37, 38, 72, 15], False)
                walk("segunda", "N", [35, 83, 32, 21], False, True)
                walk("praia-leste", "S", [37, 38, 72, 15], False, True)
                print(edition, "Seafoam", flush=True)
                for name, pos in (("19", [91, 12, 3, 0]), ("20", [91, 53, 19, 0])):
                    prepare(s, pos, True)
                    report["save"][name] = s.save(pos, Path(tmp) / (name + ".sav"))
                    photo("continue-" + name)
            if s.allocation_errors:
                raise ValueError(s.allocation_errors)
            (out / "campo.json").write_text(json.dumps(report, separators=(",", ":")) + "\n")
        except Exception:
            photo("falha")
            raise
        finally:
            s.c.stop()


if __name__ == "__main__":
    lib, base, final, folder = map(Path, sys.argv[1:5])
    for edition in sys.argv[5:] or ("Normal", "Hard"):
        root = folder / edition
        verify(lib, edition, base, root / "antes", True)
        verify(lib, edition, final, root / "depois", False)
        with ZipFile(folder / (edition + ".zip"), "w", ZIP_DEFLATED) as archive:
            for path in sorted(root.glob("*/*")):
                if path.suffix in (".png", ".json") and path.name != "falha.png":
                    archive.write(path, path.relative_to(root))
