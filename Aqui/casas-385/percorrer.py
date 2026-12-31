"""Percorrer as casas de origem com os comandos históricos, nas duas ROMs atuais."""

import argparse
import ctypes
import json
import sys
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "tools/porymap"), str(ROOT / "mods/hoenn/gen1-4-fire-emerald")]
from campanha import registry
from provar import FAMILY_HOMES, FireRun, SAVE1, map_header

HOUSES = (*range(2, 17), *range(18, 32))
NAMES = registry()[0]
IDS = {v: k for k, v in NAMES.items()}
DPAD = {0: 0, 16: 64, 32: 128, 64: 32, 128: 16}  # libretro → mGBA
HEADER = 0x02001AA0  # layout, eventos e scripts carregados na EWRAM


def inputs(record, leg):
    rows = record[leg]
    start = next(i for i, (_, _, key) in enumerate(rows) if key == 16)
    for _, count, key in rows[start:]:
        if key not in DPAD:
            break  # O menu SAVE é percorrido pelo leitor de tela de FireRun.
        yield count, DPAD[key]


def plan(archive, home):
    def read(n):
        return json.loads(archive.read(f"casas/{n:02}/resultado.json"))

    record = read(home)
    if 10 <= home <= 16:
        # A chegada em Sevii mudou de (5,8) para (4,8). Usar o mesmo
        # trajeto da sala de Viridian, sem alterar a porta ou o retorno.
        assert record["first"][1:] == [5, 8]
        record["first"][1:] = [4, 8]
        record["controls"] = read(2)["controls"]
    return record


def tutorial(run):
    # Roteiro de divisas-376/travessias.py, agora na calçada da casa em Rustboro.
    for _ in range(30):
        pixel = ctypes.string_at(run.c.image() + 4 * (24 * 240 + 177), 3)
        if pixel == bytes([99, 99, 99]):
            break
        run.press(1, 2, 75)
    else:
        raise AssertionError("Menu do tutorial ausente")
    for key in [128] * 3 + [1] * 5 + [128] * 2:
        run.press(key, 2, 75)
    for i in range(36):
        run.press(1, 2, 75 if i == 0 else 44)
    for _ in range(18):
        if run.unlocked():
            return
        run.press(2, 2, 44)
    assert run.unlocked(), "A ligação para Stone não terminou"


def route(core, rom, data, seed, work, dest, home, record):
    original, living, bedroom = unpack_from("<3H", data, FAMILY_HOMES + 12 * (home - 1))
    for n, name in zip((original, living, bedroom), ("original", "living", "bedroom")):
        assert NAMES[divmod(n, 256)] == record[name], (home, name, n)
    city, x, y = record["start"]
    log = {}
    run = FireRun(core, rom, seed, work, 0x081A7A31)

    def observe(label, expected, active):
        pos = [NAMES[run.location()], *run.position()]
        assert run.unlocked() and pos == expected, (home, label, pos, expected)
        assert run.var(0x40F7) == home and run.var(0x40FD) == int(home < 17)
        ptr = [core.read32(HEADER + k) for k in (0, 4, 8)]
        want = list(unpack_from("<3I", data, map_header(data, active)))
        assert ptr == want, (home, label, ptr, want)
        log[label] = dict(pos=pos, ativo=NAMES[divmod(active, 256)], ponteiros=ptr)
        image = Image.frombytes("RGBA", (240, 160), ctypes.string_at(core.image(), 240 * 160 * 4))
        image.convert("RGB").save(dest / (label + ".png"))

    def travel(leg, stages):
        previous = run.location()
        for count, key in inputs(record, leg):
            core.frames(count, key)
            if run.location() != previous and run.unlocked():
                label, ref, active = stages.pop(0)
                observe(label, record[ref], active)
                previous = run.location()
        assert not stages, (home, leg, stages, run.location(), run.position())

    # Única preparação. Da calçada em diante, só botões e leitura de memória.
    speed = core.read32(0x030052D0) + 30
    core.write8(speed, (core.read8(speed) & ~7) | 2)
    for var, value in [(0x40F7, home), (0x40FD, int(home < 17))]:
        core.write16(core.read32(SAVE1) + 0x2198 + 2 * (var - 0x4000), value)
    try:
        run.warp(IDS[city], x, y)
    except AssertionError:
        # As cenas de chegada mantêm o controle bloqueado após a transição.
        if home not in (13, 20, 22, 26) or run.location() != IDS[city] or run.unlocked():
            raise
        if home == 20:
            tutorial(run)
            assert run.position() == (x, y + 1)
            run.press(64, 10, 64)
        else:
            core.frames(400, 0)
            for step in range(40):
                if run.unlocked():
                    break
                run.press(1 if step % 2 else 2, 2, 76)
            assert run.unlocked(), (home, run.position())
            if home == 13 and run.position() == (x - 1, y):
                run.press(16, 10, 64)
    town = IDS[city][0] * 256 + IDS[city][1]
    observe("rua", record["start"], town)
    travel("controls", [("sala", "first", living), ("quarto", "second", bedroom)])
    observe("antes", record["before"]["map"], bedroom)
    log["save"] = run.save_continue(dest / "jogo.sav")
    observe("continue", record["after"]["map"], bedroom)
    travel("cold", [("descida", "third", living), ("saida", "last", town)])
    assert run.location() == IDS[city] and run.position() == (x, y) and run.unlocked()
    (dest / "resultado.json").write_text(json.dumps(log, indent=2) + "\n")


def collect(lib, ed, folder, cases):
    if tuple(cases) == HOUSES and folder.exists():
        raise FileExistsError(f"Escolha uma pasta de saída vazia · {folder}")
    core = ctypes.CDLL(str(lib.resolve()))
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    rom = ROOT / f"roms/Pokemon-Journey-Gen1-4-{ed}.gba"
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    data = rom.read_bytes()
    with ZipFile(HERE.parent / f"ia6-kanto/interiores/{ed}.zip") as archive:
        for home in cases:
            rec = plan(archive, home)
            dest = folder / f"{home:02}"
            dest.mkdir(parents=True)
            with TemporaryDirectory() as tmp:
                try:
                    route(core, rom, data, seed, Path(tmp), dest, home, rec)
                    print(ed, home, rec["city"], "OK", flush=True)
                finally:
                    core.stop()
    if tuple(cases) == HOUSES:
        with ZipFile(folder.parent / f"{ed}.zip", "w", ZIP_DEFLATED, compresslevel=9) as out:
            out.writestr("rom.sha256", sha256(data).hexdigest() + "\n")
            for path in sorted(folder.glob("*/*")):
                out.write(path, path.relative_to(folder))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Execute sem -O para manter as verificações.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bridge", type=Path)
    parser.add_argument("edition", choices=["Normal", "Hard"])
    parser.add_argument("out", type=Path)
    parser.add_argument("homes", nargs="*", type=int)
    args = parser.parse_args()
    collect(args.bridge, args.edition, args.out / args.edition, args.homes or HOUSES)
