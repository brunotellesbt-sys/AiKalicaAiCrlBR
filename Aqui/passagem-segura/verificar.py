"""Reprodução de campo em mGBA. Somente o começo de cada trecho é preparado."""

import ctypes
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "apoio-surf-b"))
from campo import Atlas, Field, REV

# Nome da origem, destino, direção e casas de partida e chegada.
CASES = (
    ("Sea472", "Coast28", "S", 22, 13, 7, 0),
    ("Sea482", "Coast28", "L", 14, 1, 0, 1),
    ("Sea040", "Sea046", "L", 31, 9, 0, 1),
    ("Sea120", "Sea124", "L", 2, 6, 0, 3),
    ("Sea440", "Sea441", "L", 14, 1, 0, 1),
    ("Sea495", "Coast01", "S", 1, 25, 0, 0),
    ("Sea000", "Coast07", "S", 1, 5, 0, 0),
    ("Sea040", "Coast23", "S", 9, 9, 0, 0),
)
TEMP_COUNT = 0x02035B3C


def record(lib, roms, ed, folder, save_only=False):
    folder.mkdir(exist_ok=True, parents=True)
    rom = roms / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    atlas = Atlas(rom)
    digest = sha256(atlas.g.data).hexdigest()
    seed = HERE.parent / f"provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    for n, b, direction, x, y, u, v in CASES:
        if save_only and n not in ("Sea472", "Sea120", "Sea440"):
            continue
        key = n + "-" + b
        with TemporaryDirectory() as tmp:
            field = Field(lib, rom, seed, Path(tmp), folder, atlas)
            c = field.c
            log = {"rom": digest, "steps": [], "status": "ok"}

            def photo(tag):
                raw = ctypes.string_at(c.image(), 240 * 160 * 4)
                image = Image.frombytes("RGBA", (240, 160), raw)
                image.convert("RGB").save(folder / f"{key}-{tag}.png")

            def step(act):
                log["steps"].append([act, *field.state(), field.g.unlocked(), c.read16(TEMP_COUNT)])

            try:
                field.check("inicio", n, x, y, True, None)
                c.frames(100, 0)
                step("inicio")
                photo("entrada")
                for i in range(30):
                    action, name, col, row = (
                        (direction, b, u, v), (REV[direction], n, x, y)
                    )[i % 2]
                    try:
                        field.check(action, name, col, row, True, None)
                    except AssertionError:
                        step(action)
                        log["status"] = "falha"
                        photo("falha")
                        c.frames(300, 0)
                        step("espera")
                        photo("espera")
                        break
                    step(action)
                    if i in (0, 1, 4, 6, 7, 28, 29):
                        photo(str(i + 1))
                    if save_only and i in (4, 5):
                        field.c.frames(120, 0)
                        save = f"{key}-{i + 1}.sav"
                        digest_sav = field.g.save_continue(folder / save)
                        log.setdefault("saves", {})[save] = digest_sav
                        step("continue")
                        assert field.g.unlocked() and field.state() == (*atlas.ids[name], col, row, True)
                        photo("continue-" + str(i + 1))
            finally:
                c.stop()
            print(ed, key, log["status"], flush=True)
            (folder / f"{key}.json").write_text(json.dumps(log))


def pack(out, ed):
    with ZipFile(HERE / f"{ed}.zip", "w", ZIP_DEFLATED) as z:
        for stage in ("base", "candidato", "retorno"):
            path = out / stage / ed
            assert len(list(path.glob("*.json"))) == (3 if stage == "retorno" else len(CASES))
            for f in sorted(path.iterdir()):
                if f.suffix in (".png", ".json", ".sav"):
                    z.write(f, stage + "/" + f.name)


if __name__ == "__main__":
    lib, base, current, out = map(Path, sys.argv[1:5])
    ed, batch = sys.argv[5:]
    if batch == "empacotar":
        pack(out, ed)
    else:
        assert batch in {"base", "candidato", "retorno"}
        record(lib, base if batch == "base" else current, ed, out / batch / ed, batch == "retorno")
