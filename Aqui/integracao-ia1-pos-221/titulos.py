"""Reabre os dois títulos do #219 e confere as quatro seções adicionais no #221."""

import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "Aqui/provas-ia2-gen1-4/crise-sootopolis"))
from secoes import POINTS, Regional, execute, play, validate
from conferir_duas_ligas import chain, slots, story

PACK = ROOT / "mods/hoenn/gen1-4-escadas-ligas"
BASE = ROOT / "Aqui/provas-ia2-gen1-4/crise-sootopolis/segundo-hall"
BUILD = json.loads((PACK / "manifest.json").read_bytes())


def verify(folder, ed, order):
    def read(name):
        return (folder / ed / name).read_bytes()

    stages = [(f"secao-{sec}", [76, n], [x, y], 4, 8) for sec, (n, x, y) in enumerate(POINTS, 209)]
    screens = chain(read, ed, order, BASE, "dois-titulos.sav", stages, build=BUILD, validate=validate)
    for sec, (name, *_) in enumerate(stages, 209):
        for key in (f"entrada-{sec}", name + "-continue"):
            assert screens[key]["secao"] == sec and screens[key]["kanto"] == 1
        story(slots(read(order + "/" + name + ".sav"))[1][1], True, True, True, order == "B")
    report = json.loads(read(order + "/resultado.json"))
    return dict(origem=report["bateria_sha256"], secoes=[s["secao"] for k, s in screens.items()
                                                        if k.endswith("-continue")])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    execute(play, BASE, "dois-titulos.sav", Regional, build=BUILD, validate=validate)
    print(verify(Path(sys.argv[5]), sys.argv[1], sys.argv[2]))
