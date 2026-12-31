"""Reabrir sete saves anteriores. A partir de Continue, usar apenas controles."""

import ctypes
import json
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "mods/hoenn/gen1-4-fire-emerald"))
from provar import FireRun

PORTS = {
    (17, 0): ("rota", (0, 19, 16, 51), (76, 49)),
    (76, 30): ("ilha", (0, 6, 5, 31), (76, 57)),
    (76, 19): ("JourneyRoute12SailorsLodge", (76, 17, 11, 41), (76, 45)),
    (76, 29): ("JourneyCinnabarSailorsLodge", (37, 8, 7, 15), (76, 47)),
    (76, 38): ("JourneyPalletTownPortLodge", (37, 0, 18, 24), (76, 41)),
    (76, 39): ("JourneyRoute19PortLodge", (37, 37, 4, 16), (76, 46)),
}
DEOXYS = (98, 32)


def battery(ed, key):
    if key == DEOXYS:
        return f"provas-gen1-4/ia4/deoxys/{ed}/partidas.zip", "188/camara.sav"
    name = PORTS[key][0]
    if name in ("rota", "ilha"):
        return "ia6-kanto/interiores/abertura-e-portos.zip", f"{ed}/{name}/jogo.sav"
    return "provas-gen1-4/ia3/lavender-v10/baterias-v10.zip", f"{ed}/{name}.sav"


def replay(core, rom, ed, key, tmp, dest):
    source, entry = battery(ed, key)
    seed = tmp / "origem.sav"
    with ZipFile(HERE.parent / source) as z:
        seed.write_bytes(z.read(entry))
    run = FireRun(core, rom, seed, tmp, 0x081A7A31)
    record = dict(origem=source, arquivo=entry, sha256=sha256(seed.read_bytes()).hexdigest())
    tag = "%d.%d" % key

    def observe(label):
        assert run.unlocked(), (label, run.location(), run.position())
        record[label] = [*run.location(), *run.position()]
        image = Image.frombytes("RGBA", (240, 160), ctypes.string_at(core.image(), 240 * 160 * 4))
        image.convert("RGB").save(dest / f"{tag}-{label}.png")

    def cross(button, target, label):
        for _ in range(4):
            run.press(button, 7, 183)
            if run.location() == target:
                observe(label)
                return
        raise AssertionError((tag, label, target, run.location(), run.position()))

    def save(label):
        path = dest / f"{tag}-{label}.sav"
        record[label + "_sha256"] = run.save_continue(path)
        observe(label)

    try:
        assert run.location() == key
        observe("inicio")
        if key == DEOXYS:
            assert run.position() == (4, 23)
            for direction, count in [("up", 3), ("right", 10), ("up", 17), ("right", 2)]:
                run.walk(direction, count)
            assert run.position() == (16, 3), run.position()
            cross(64, (24, 4), "saida")
            save("continua")
            return record

        _, outside, port = PORTS[key]
        cross(128, outside[:2], "saida")
        assert tuple(record["saida"]) == outside, record
        cross(64, port, "porto")
        save("continua")
        cross(128, outside[:2], "retorno")
        assert record["saida"] == record["retorno"]
        if key == (17, 0):
            save("rua")
            cross(64, port, "reentrada")
            cross(128, outside[:2], "final")
            assert record["reentrada"] == record["porto"] and record["final"] == record["saida"]
        return record
    finally:
        core.stop()


def run(lib, ed, dest):
    core = ctypes.CDLL(str(lib.resolve()))
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    rom = ROOT / f"roms/Pokemon-Journey-Gen1-4-{ed}.gba"
    cases = {}
    dest.mkdir(exist_ok=True, parents=True)
    for key in [*PORTS, DEOXYS]:
        with TemporaryDirectory() as tmp:
            cases["%d.%d" % key] = replay(core, rom, ed, key, Path(tmp), dest)
            print(ed, key, "OK", flush=True)
    report = dict(edicao=ed, rom=sha256(rom.read_bytes()).hexdigest(), casos=cases)
    (dest / "resultado.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Ative as verificações de campo")
    run(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]))
