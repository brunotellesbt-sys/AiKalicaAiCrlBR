"""Ensaio isolado de Surf por 0.29 e 95.67. Só gera cartuchos temporários."""

import argparse
from hashlib import sha256
import ctypes
from pathlib import Path
from runpy import run_path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "Aqui/provas-gen1-4/ia3/rota114"), str(ROOT / "tools/hoenn")]
from ligacao import ARCHIVE, verify
from travessias import HERE as BASE, Voyage, bridge
from costa import Coast, routes
from build_gen1_4_good_rod import map_header, pointer

M = run_path(str(ROOT / "mods/hoenn/gen1-4-fachadas/fachadas.py"))
BASE_SHA = {
    "Normal": "290090350640c2a66e2551fe6910588e1d04ff30b66d2bf967d1bb196333a9ee",
    "Hard": "10b0f95a718dbdace436ee6dd06f082d9ac45d81e592351fe2b6a3431af3fdda",
}
PILOT = {
    "Normal": "5cce03c53d0af9e31b7ea9f1910f9be779899078e14348b3f291804334544ecf",
    "Hard": "f157715e52c228892042a537ea30fe96de4ca888ef9d570910edd787fcc79957",
}


def digest(data):
    return sha256(data).hexdigest()


def assemble(tmp):
    obj, raw = tmp / "janela.o", tmp / "janela.bin"
    subprocess.run(["arm-none-eabi-as", "-o", obj, HERE / "janela.s"], check=True)
    subprocess.run(
        ["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", obj, raw], check=True
    )
    return raw.read_bytes()


def experiment(source, ed, code):
    if digest(source) != BASE_SHA[ed]:
        raise ValueError("O ensaio requer o par de 3d9c8537")
    sea = 0x5F43
    view = Coast(source)
    assert view.gap()["missing_columns"] == 63
    data = bytearray(source)

    def put(at, fmt, *values):
        struct.pack_into("<" + fmt, data, at, *values)

    def address(at, p):
        put(at, "I", p + 0x08000000)

    def head(n):
        return map_header(source, n)

    def layout(n):
        return view.layout(*divmod(n, 256))

    def terrain(n, x, y):
        return view.word((*divmod(n, 256), x, y))

    # Faixa zerada no terceiro banco de treinadores, só nesta cópia temporária.
    start = 0x50D000
    assert not any(source[start : start + 0x1300])
    for i, n in enumerate([sea, 29]):
        new = [(4, 1, 0, 29), (3, -1, 95, 67)][i]
        links = layout(n)[3]
        assert len(links) == 2
        at = start + 0x1200 + 0x40 * i
        address(head(n) + 12, at)
        put(at, "I", 3)
        address(at + 4, at + 8)
        for j, item in enumerate(links + [new]):
            put(at + 8 + 12 * j, "IiBBxx", *item)
    width = 71
    header = pointer(source, head(sea))
    put(header, "I", width)
    address(header + 12, start)
    for y in range(32):
        for x in range(width):
            if x < 7:
                tile = terrain(sea, x, y)
            elif 17 <= y <= 19:
                tile = 0x1189 if x >= 60 and y == 17 else 0x1170
            elif x >= 60:
                tile = terrain(29, (x - 70) % 2, max(0, y - 1))
            elif y in (16, 20) or x == 7:
                tile = 0x15F9
            else:
                tile = 0x1170
            put(start + 2 * (width * y + x), "H", tile)
    for y in [17, 18]:
        assert terrain(29, 0, y) == 0x15F9
        put(layout(29)[2] + 2 * 40 * y, "H", 0x1170)
    if code:
        at = 0x4F3900
        assert not any(source[at : at + len(code)])
        data[at : at + len(code)] = code
        data[M["HOOK"] : M["HOOK"] + 4] = M["call"](at)
        # A projeção provisória só atende o corredor x=7..70 em y=17..19.
        assert source[0x17AF96:0x17AF9A] == bytes.fromhex("2b88073b")
        delta = 0x4F3A00 - 0x17AF9A
        put(0x17AF96, "HH", 0xF000 | (delta >> 12), 0xF800 | ((delta >> 1) & 2047))
        assert digest(data) == PILOT[ed]
    result = bytes(data)
    paths = routes(Coast(result))
    assert {k: len(v) for k, v in paths.items()} == dict(rota115=154, cinnabar=288)
    return result


def journeys(lib, folder, out):
    core = bridge(lib)
    core.read32.restype = ctypes.c_uint32
    archive = BASE / "provas.zip"
    assert digest(archive.read_bytes()) == ARCHIVE
    original = Voyage.travel
    with ZipFile(archive) as z:
        for ed in PILOT:
            rom = folder / f"Pokemon-Journey-Gen1-4-{ed}.gba"
            for mode in ("sem", "com"):
                seed = z.read(f"{ed}/{mode}/rio.sav")
                first = {
                    ("Normal", "sem"): 0,
                    ("Normal", "com"): 39,
                    ("Hard", "sem"): 12,
                    ("Hard", "com"): 140,
                }
                for delay in dict.fromkeys(
                    [first[ed, mode], 0, 12, 39, 78, 140, 65, 323]
                ):
                    dest = out / ed / (mode + str(delay))

                    # Só muda a espera antes do primeiro botão da partida.
                    def drive(game, steps):
                        if not game.steps:
                            game.c.frames(delay, 0)
                        original(game, steps)

                    Voyage.travel = drive
                    try:
                        verify(core, rom, seed, dest)
                        break
                    except AssertionError as error:
                        print(ed, mode, delay, repr(error), file=sys.stderr)
                    finally:
                        Voyage.travel = original
                else:
                    raise RuntimeError((ed, mode, "percursos incompletos"))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("roms", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--bridge", type=Path)
    args = p.parse_args()
    args.out.mkdir(parents=True)
    with TemporaryDirectory() as work:
        tmp = Path(work)
        code = assemble(tmp)
        for stage in ("geometria", "corrigido"):
            folder = tmp / stage
            folder.mkdir()
            for ed in PILOT:
                n = f"Pokemon-Journey-Gen1-4-{ed}.gba"
                data = experiment(
                    (args.roms / n).read_bytes(),
                    ed,
                    code if stage == "corrigido" else None,
                )
                (folder / n).write_bytes(data)
                print(stage, ed, digest(data))
            if args.bridge:
                lib = args.bridge.resolve()
                result = subprocess.run(
                    [sys.executable, HERE / "sonda.py", lib, folder, args.out / stage]
                )
                if stage == "corrigido":
                    result.check_returncode()
                    for lane in (1, 2):
                        subprocess.run(
                            [
                                sys.executable,
                                HERE / "sonda.py",
                                lib,
                                folder,
                                args.out / f"linha{17 + lane}",
                                str(lane),
                            ],
                            check=True,
                        )
                    subprocess.run(
                        [
                            sys.executable,
                            HERE / "baterias.py",
                            lib,
                            folder,
                            args.out / "baterias",
                        ],
                        check=True,
                    )
                    journeys(lib, folder, args.out / "viagens")
                else:
                    assert result.returncode == 2


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Usar Python sem -O.")
    main()
