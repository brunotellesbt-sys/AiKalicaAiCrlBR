"""Conversa em 96.106, inventário e Continue. A mochila cheia usa uma cópia descartável."""

import ctypes
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys
from tempfile import TemporaryDirectory

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
gift = run_path(str(HERE / "montar.py"))
FireRun = run_path(str(HERE.parent / "gen1-4-circuit-servicos/provar.py"))["FireRun"]
Services = run_path(str(HERE.parent / "gen1-4-dewford-ivs/test_services.py"))["Services"]


def run(lib, base, updated, output, edition):
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder = output / edition
    folder.mkdir(exist_ok=True, parents=True)
    seed = ROOT / "Aqui/provas-gen1-4/ia3/recifes-vermilion" / edition / "areia-antes.sav"
    filename = f"Pokemon-Journey-Gen1-4-{edition}.gba"
    report = {"save_inicial": sha256(seed.read_bytes()).hexdigest()}

    def frame(tag):
        path = folder / (tag + ".png")
        Image.frombytes("RGBA", (240, 160), ctypes.string_at(c.image(), 240 * 160 * 4)).convert(
            "RGB"
        ).save(path)
        report[path.name] = sha256(path.read_bytes()).hexdigest()

    def state():
        assert g.location() == (96, 106) and g.position() == (2, 7) and g.unlocked()
        return [svc.quantity(gift["ELECTIRIZER"]), g.flag(gift["RECEIVED"])]

    def talk(tag, expected):
        assert 2 in g.visible()
        g.press(64, 2, 16)
        g.press(1, 2, 105)
        assert not g.unlocked()
        for i in range(15):
            if g.unlocked():
                break
            frame(f"{tag}-{i}")
            g.press(1, 2, 100)
        report[tag] = state()
        print(edition, tag, report[tag], flush=True)
        assert report[tag] == expected

    for name, roms in (("antes", base), ("lotada", updated), ("depois", updated)):
        rom = (roms / filename).resolve()
        digest = sha256(rom.read_bytes()).hexdigest()
        report[name + "_sha256"] = digest
        with TemporaryDirectory() as tmp:
            g = FireRun(c, rom, seed, Path(tmp), 0x081A7A31)
            svc = Services(g)
            try:
                g.warp((96, 106), 2, 7)
                c.frames(160, 0)
                assert state() == [0, False], state()
                if name == "antes":
                    talk("original", [0, False])
                    continue
                if name == "lotada":
                    # Simular falta de espaço só nesta cópia. Não tocar na flag nem no presente.
                    pocket = c.read32(0x02006B74)
                    mask = c.read16(c.read32(0x030052D0) + 0xB4)
                    empty = [pocket + 4 * i for i, (item, _) in enumerate(svc.slots(0)) if not item]
                    assert empty
                    for slot in empty:
                        c.write16(slot, 65)
                        c.write16(slot + 2, mask ^ 1)
                    talk("sem-espaco", [0, False])
                    # Liberar um espaço e pedir novamente ao mesmo morador.
                    c.write16(empty[-1], 0)
                    c.write16(empty[-1] + 2, mask)
                    talk("nova-tentativa", [1, True])
                    continue
                talk("entrega", [1, True])
                talk("repetir", [1, True])
                report["save"] = svc.save_and_continue((folder / "circuit.sav").resolve())
                assert state() == [1, True]
                talk("continue", [1, True])
            finally:
                c.stop()
    (folder / "prova.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    for edition in ("Normal", "Hard"):
        run(*map(Path, sys.argv[1:]), edition)
