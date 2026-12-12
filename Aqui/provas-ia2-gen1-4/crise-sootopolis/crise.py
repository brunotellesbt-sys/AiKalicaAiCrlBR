"""Continua as baterias do PR 198 com as duas edições públicas do PR 200."""

import argparse
import ctypes
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "campanha-v11"))
from seguir import DOWN, FIELD, GYM_BUILD, HERE, UP, A, Journey, digest
from verificar_v11 import slots, transition


def chegar(g, loc, x, y):
    # As cenas automáticas começam antes de voltarem os controles.
    g.steps.append({"posicionar": [*loc, x, y], "entrada": len(g.inputs)})
    assert g.unlocked()
    try:
        g.warp(loc, x, y)
    except AssertionError:
        assert g.location() == loc and not g.unlocked()


def campanha(g):
    assert g.state()["insignias"] == [191, 255, 255] and g.var(0x405E) == 1
    assert not g.flag(0x11D)
    g.heal()
    g.face((0, 35), (13, 16))
    g.capture("rota120")
    g.win("kecleon", 0, [0x11D])
    assert next(e for e in g.steps if "duelo" in e)["adversarios"][0]["especie"] == 352
    chegar(g, (0, 7), 43, 32)
    g.capture("chegada")
    g.press(0, 780, 0)
    g.capture("confronto")
    g.chat()
    assert g.var(0x405E) == 2 and not g.flag(0x3CD)
    g.face((0, 7), (20, 37))
    g.capture("steven")
    g.chat()
    assert g.location() == (24, 37) and g.flag(0x133)
    g.checkpoint("entrada")
    g.face((24, 42), (9, 14))
    for _ in range(28):
        g.press(A, wait=90)
    g.press(0, 200, 0)
    g.capture("pergunta")
    g.press(DOWN, wait=36)
    g.press(DOWN, wait=36)
    g.capture("escolha")
    g.press(A, wait=60)
    g.chat()
    assert g.var(0x405E) == 3 and g.flag(0x137)
    g.checkpoint("wallace")
    chegar(g, (24, 78), 17, 13)
    g.press(0, 190, 0)
    g.capture("torre")
    g.chat()
    assert g.var(0x405E) == 4 and g.var(0x40CA) == 0
    g.checkpoint("pilar")
    g.locate((24, 85), (14, 10))
    g.walk(UP)
    g.capture("topo")
    g.chat()
    assert g.var(0x405E) == 5 and g.var(0x40CA) == 1
    g.checkpoint("dragao")
    chegar(g, (0, 7), 43, 32)
    g.capture("volta")
    g.press(0, 1150, 0)
    g.capture("voo")
    g.press(0, 1800, 0)
    g.capture("ceu")
    g.chat()
    g.checkpoint("rayquaza")
    assert g.location() == (0, 7) and g.position() == (43, 32)
    assert not g.flag(0x53) and g.var(0x405E) == 5 and g.var(0x40CA) == 3
    assert g.state()["insignias"] == [191, 255, 255]
    # Confira a indicação do objetivo seguinte numa visita à porta. O último
    # SAVE permanece na saída do Centro Pokémon de Sootopolis.
    g.hint(6, "resgate")
    g.capture("guia-fechado")


def execute(play, folder, source, game=Journey, *, build=GYM_BUILD, validate=transition):
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    p = argparse.ArgumentParser(description=play.__doc__)
    p.add_argument("edition", choices=["Normal", "Hard"])
    p.add_argument("order", choices=["A", "B"])
    p.add_argument("rom", type=Path)
    p.add_argument("bridge", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    if isinstance(source, dict):
        source = source[a.order]
    sha = digest(a.rom.read_bytes())
    assert sha == build[a.edition]["rom_sha256"]
    c = ctypes.CDLL(str(a.bridge.resolve()))
    c.read32.restype = ctypes.c_uint32
    c.image.restype = ctypes.c_void_p
    with TemporaryDirectory() as tmp:
        seed = Path(tmp) / Path(source).name
        original = a.order + "/" + source
        with ZipFile(folder / (a.edition + ".zip")) as z:
            seed.write_bytes(z.read(original))
        raw = seed.read_bytes()
        g = game(c, a.rom.resolve(), seed, Path(tmp), FIELD)
        try:
            g.output = a.output / a.edition / a.order
            g.output.mkdir(parents=True, exist_ok=True)
            g.inputs = []
            g.meta = {
                "edicao": a.edition,
                "ordem": a.order,
                "rom_sha256": sha,
                "bateria": original,
                "bateria_sha256": digest(raw),
            }
            g.steps = []
            g.fast_text()
            g.capture("partida")
            play(g)
            g.write()
            slot = slots(raw)[1]
            for e in g.steps:
                if "save" in e:
                    slot = validate((g.output / e["save"]["arquivo"]).read_bytes(), e, slot)
        except Exception:
            g.photo("falha")
            g.write()
            raise
        finally:
            c.stop()


if __name__ == "__main__":
    execute(campanha, HERE, "clima/clima.sav")
