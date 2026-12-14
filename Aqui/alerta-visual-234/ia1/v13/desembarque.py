"""Compara saves com e sem Surf e testa a saída de Water Path nos dois níveis."""
import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from capturar import DOWN, FIELD, LEFT, RIGHT, UP, Regional, digest


def play(core, rom, data, folder, name, x, y, mode, start, reproduce):
    result = dict(arquivo=name, sha256=sha256(data).hexdigest(), percurso=[])
    path = result["percurso"]
    active = mode == "surf"

    def check(xx, yy, surfing):
        point = [*game.position(), game.surfing()]
        path.append(point)
        assert game.location() == (37, 56) and game.unlocked(), (name, path)
        assert point == [xx, yy, surfing], (name, [xx, yy, surfing], path)

    def press(key):
        pos = game.position()
        for _ in range(2):
            game.press(key, 1, 94)
            if game.position() != pos:
                break

    def step(key, xx, yy, surfing):
        press(key)
        check(xx, yy, surfing)

    def save(xx, yy, surfing, label):
        result[label] = game.save_continue(tmp / f"{label}.sav")
        check(xx, yy, surfing)
        assert game.progress() == initial, name

    with TemporaryDirectory() as temp:
        tmp = Path(temp)
        seed = tmp / "partida.sav"
        seed.write_bytes(data)
        game = Regional(core, rom, seed, tmp, FIELD)
        game.output, game.inputs, game.steps, game.meta = folder, [], [], {}
        try:
            initial = game.progress()
            assert initial["insignias"] == [255, 255, 255]
            if start != "terra":
                check(x + 2, y, active)
                step(LEFT, x + 1, y, active)
                if not reproduce:
                    # Uma margem reparada pode barrar a entrada ou desembarcar.
                    press(LEFT)
                    if game.position() == (x, y):
                        check(x, y, False)
                        save(x, y, False, "desembarque")
                    else:
                        check(x + 1, y, True)
                        step(UP, x + 1, y - 1, True)
                        step(LEFT, x, y - 1, False)
                        save(x, y - 1, False, "desembarque")
                    result["comandos"] = game.inputs
                    return result
                step(LEFT, x, y, active)
                step(DOWN, x, y + 1, active)
                save(x, y + 1, active, "grama")
            else:
                check(x, y + 1, active)
            if active:
                # Em terra ainda com Surf, sair pelo mar e desembarcar uma linha acima.
                step(UP, x, y, True)
                step(RIGHT, x + 1, y, True)
                step(UP, x + 1, y - 1, True)
                step(LEFT, x, y - 1, False)
                save(x, y - 1, False, "recuperacao")
                if start == "terra":
                    frame = game.photo(Path(name).stem + "-saida")
                    frame["sha256"] = digest(folder / frame["arquivo"])
                    result["quadro"] = frame
                step(DOWN, x, y, False)
                step(DOWN, x, y + 1, False)
            else:
                step(UP, x, y, False)
                step(DOWN, x, y + 1, False)
            assert game.progress() == initial
            result["comandos"] = game.inputs
            return result
        finally:
            core.stop()


def audit(args, ed, core, archive, public):
    rom = args.roms.resolve() / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    report = dict(rom=digest(rom), reproduzir=args.reproduzir, casos=[])
    if args.reproduzir:
        manifest = HERE.parents[3] / "mods/hoenn/gen1-4-ocupacao-silph/manifest.json"
        silph = json.loads(manifest.read_bytes())[ed]
        assert silph["parent_sha256"] == public["sha256"]
        assert report["rom"] in (public["sha256"], silph["rom_sha256"])
    folder = args.out / ed
    folder.mkdir(parents=True, exist_ok=True)
    for x, y in ((15, 8), (18, 19)):
        for mode in (("surf", "pe") if args.reproduzir else ("surf",)):
            stem = f"{x + 2}-{y}-{mode}"
            source = json.loads(archive.read(f"{ed}/{stem}.json"))
            assert source["origem"] == public["sha256_base_243"]
            assert source["rom"] == public["sha256"]
            for start in (("v12", "v13", "terra") if args.reproduzir else ("v12", "v13")):
                name = f"{start}-{stem}.sav"
                data = archive.read(f"{ed}/{name}")
                assert len(data) == 131072 and sha256(data).hexdigest() == source[start]
                case = play(core, rom, data, folder, name, x, y, mode, start, args.reproduzir)
                print(ed, name, case["percurso"][-1], flush=True)
                report["casos"].append(case)
    (folder / "desembarque.json").write_text(json.dumps(report, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("roms", "lib", "out"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--reproduzir", action="store_true", help="Testar os dois estados da v13")
    parser.add_argument("--edicao", choices=("Normal", "Hard"))
    args = parser.parse_args()
    core = ctypes.CDLL(str(args.lib.resolve()))
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    public = json.loads((HERE / "publicacao.json").read_bytes())
    with ZipFile(HERE / "legado-agua.zip") as archive:
        for ed in ([args.edicao] if args.edicao else ("Normal", "Hard")):
            audit(args, ed, core, archive, public["edicoes"][ed])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python sem -O.")
    main()
