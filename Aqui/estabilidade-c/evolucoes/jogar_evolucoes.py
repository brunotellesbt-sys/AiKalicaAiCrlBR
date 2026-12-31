"""Usa Rare Candy pelo menu, salva e reabre o jogo nas duas edições."""
import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
from struct import unpack_from
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "Aqui/mochila"), str(ROOT / "tools/hoenn")]
from provar import Bag, FIELD, Rescue
from jornada import MAIN, PARTY, roster
from evolucoes_385 import CASES

CANDY = 102
GIVE_MON = 0x0820EAA1
BAG_INPUT = 0x0816CD2D
PARTY_INPUT = 0x081B298D
EVOLUTION = 0x08132339
EVOLUTION_TASK = 0x0813286D


def snapshot(b):
    team = roster(b.c)
    assert len(team) == b.c.read8(PARTY - 8)
    for i, mon in enumerate(team):
        addr = PARTY + i * 100
        mon["pid"] = b.c.read32(addr)
        mon["item"] = unpack_from("<H", b.block(addr, 0)[2], 2)[0] & 1023
        mon["sha256"] = sha256(bytes(b.c.read8(addr + j) for j in range(100))).hexdigest()
    return dict(equipe=team, mochila=sorted([k, v] for k, v in b.totals().items()))


def show_team(b, name):
    g = b.run
    assert g.unlocked()
    b.key(8)
    actions = [b.c.read8(0x0203AEA0 + i) for i in range(b.c.read8(0x0203AEAE))]
    delta = actions.index(1) - b.c.read8(0x0203AE9C)
    b.key(128 if delta > 0 else 64, abs(delta))
    b.key(1)
    g.press(0, 80, 0)
    assert b.task(PARTY_INPUT)
    g.photo(name)
    b.close()
    g.press(0, 60, 0)


def prepare(b, case):
    # ScriptGiveMon cria os Pokémon e o jogo escolhe seus atributos e golpes.
    for i in range(600):
        b.c.write8(PARTY + i, 0)
    b.c.write8(PARTY - 8, 0)
    assert b.native(GIVE_MON, case.source, case.level, case.held) == 0
    for species in case.partners:
        assert b.native(GIVE_MON, species, case.level, 0) == 0
    b.prepare({0: [(CANDY, case.candies)], 1: [(case.ball, 1)]})
    b.run.press(0, 60, 0)


def use(b, last):
    g = b.run
    assert b.task(PARTY_INPUT)
    start = len(g.inputs)
    seen = False
    g.press(1, wait=35)
    for _ in range(220):
        if b.c.read32(MAIN) == EVOLUTION and b.task(EVOLUTION_TASK):
            seen = True
        if b.task(BAG_INPUT if last else PARTY_INPUT):
            g.press(0, 45, 0)
            return dict(inicio=start, fim=len(g.inputs), animacao=seen, **snapshot(b))
        g.press(1, wait=35)
    raise AssertionError(("sem retorno ao menu", hex(b.c.read32(MAIN))))


def play(g, case):
    b = Bag(g)
    prepare(b, case)
    initial = snapshot(b)
    show_team(b, "antes")
    b.open_bag()
    g.press(0, 45, 0)
    assert b.task(BAG_INPUT)
    b.key(1)
    assert g.c.read16(0x02006BC4) == CANDY
    b.key(1)
    g.press(0, 50, 0)
    results = []
    for i in range(case.candies):
        results.append(use(b, i == case.candies - 1))
        if i < case.candies - 1:
            g.photo("limite")
    b.close()
    g.press(0, 60, 0)
    after = snapshot(b)
    save = g.cold("final")
    g.press(0, 80, 0)
    resumed = snapshot(b)
    show_team(b, "depois")
    assert after == resumed
    return dict(antes=initial, usos=results, depois=after, retorno=resumed, save=save, controles=g.inputs)


def record(lib, rom, ed, seed, name, folder, case, runner):
    folder.mkdir(parents=True)
    with TemporaryDirectory() as tmp:
        seedfile = Path(tmp) / "inicio.sav"
        seedfile.write_bytes(seed)
        g = Rescue(lib, rom, seedfile, Path(tmp), FIELD)
        g.inputs, g.steps, g.meta, g.output = [], [], {}, folder
        try:
            g.fast_text()
            data = runner(g, case)
        except Exception:
            g.photo("falha")
            raise
        finally:
            lib.stop()
        data.update(edicao=ed, caso=name, rom=sha256(rom.read_bytes()).hexdigest(), origem=sha256(seed).hexdigest())
        (folder / "resultado.json").write_text(json.dumps(data, indent=1) + "\n")
        print(ed, name, [(s["equipe"][0]["especie"], s["equipe"][0]["nivel"],
                          s["equipe"][0]["item"], s["animacao"]) for s in data["usos"]],
              data["depois"]["mochila"], flush=True)


def main(cases=CASES, runner=play, description=__doc__):
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("edicao", choices=["Normal", "Hard"])
    parser.add_argument("ponte", type=Path)
    parser.add_argument("saida", type=Path)
    parser.add_argument("--roms", type=Path, default=ROOT / "roms")
    parser.add_argument("--caso", choices=cases, action="append")
    args = parser.parse_args()
    ed = args.edicao
    lib = ctypes.CDLL(str(args.ponte.resolve()))
    lib.read32.restype = ctypes.c_uint32
    lib.image.restype = ctypes.c_void_p
    rom = (args.roms / f"Pokemon-Journey-Gen1-4-{ed}.gba").resolve(strict=True)
    with ZipFile(ROOT / f"Aqui/estabilidade-c/{ed}.zip") as z:
        seed = z.read("prisao/dezoito.sav")
    dest = args.saida.resolve() / ed
    for name in args.caso or cases:
        record(lib, rom, ed, seed, name, dest / name, cases[name], runner)
    if not args.caso:
        with ZipFile(dest.with_suffix(".zip"), "x", ZIP_DEFLATED) as z:
            for path in sorted(dest.glob("*/*")):
                z.write(path, path.relative_to(dest))


if __name__ == "__main__":
    main()
