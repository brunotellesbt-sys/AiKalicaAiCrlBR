"""Alinha Cinnabar à margem da ilha e completa a mata da Rota 104. Libera o retorno nas Rotas 115 e 123."""

import argparse
import json
from pathlib import Path
from runpy import run_path
import struct
import subprocess
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
FALL = run_path(str(HERE.parent / "gen1-4-fallarbor/montar.py"))
COAST = FALL["COAST"]
terrain, map_header, pointer, sha, bps, apply = (
    COAST[k] for k in ("terrain", "map_header", "pointer", "sha", "bps", "apply")
)
FACADE = run_path(str(HERE.parent / "gen1-4-fachadas/fachadas.py"))
HOOK, call = FACADE["HOOK"], FACADE["call"]
PREVIOUS, ENTRY = 0x4F3600, 0x4F3700
DRAW, BORDER = 0x151988, 0x4F3500
TABLE = FALL["APPEND"] + len(FALL["extension"]()) - 2
LAYOUT = 0x12DF210


def edits():
    # Recuar telhado, parede e tablado juntos. A porta fica em (7,14).
    for y, (left, middle) in enumerate(
        (
            (0x07E4, 0x07E5),
            (0x07EA, 0x07EB),
            (0x07ED, 0x07E2),
            (0x07EF, 0x07F0),
            (0xF3F8, 0xF3F9),
        ),
        11,
    ):
        yield 4, y, left, 0x112C if y < 15 else 0x112B
        yield 5, y, middle, left


def ledges():
    # Rota 115. Só a ponta à direita, sem abrir a faixa mais ao sul.
    yield 30, 30, 69, 0x0487, 0x04D6
    yield 30, 31, 69, 0x04D6, 0x3001
    # Rota 123. Deslocar as extremidades da fileira sul, com retorno a pé.
    for x in (56, 81):
        yield 38, x, 16, 0x0485, 0x0506
        yield 38, x, 17, 0x0506, 0x3001
    yield 38, 71, 15, 0x04FE, 0x3001
    yield 38, 71, 16, 0x0485, 0x04FE
    yield 38, 42, 16, 0x0485, 0x0506
    yield 38, 42, 17, 0x0485, 0x3001
    yield 38, 42, 18, 0x0506, 0x300E


def ledge_table():
    return b"".join(
        struct.pack("<4BHH", 0, n, x + 7, y + 7, old, new)
        for n, x, y, old, new in ledges()
    ) + bytes(2)


def extension():
    # Só o miolo de 37.8. A vista do vizinho sul começa em x=6.
    return b"".join(
        struct.pack("<4BHH", 37, 8, x + 7, y + 7, old, new)
        for x, y, old, new in edits()
    ) + bytes(2)


def border_call():
    diff = BORDER - (DRAW + 4)
    if diff % 2 or not 0 < diff < 0x400000:
        raise ValueError("Destino da borda inválido")
    return struct.pack("<HH", 0xF000 | (diff >> 12), 0xF800 | ((diff >> 1) & 2047))


def changes(source, migrate, border):
    if terrain(source, 37, 8)[:2] != (24, 20):
        raise ValueError("Dimensões de Cinnabar divergentes")
    # Só o terminal de 37.8 usa 0x3ED. Unir a moldura à metade esquerda da vigia.
    bank = pointer(source, pointer(source, map_header(source, 0x2508)) + 20)
    wall = pointer(source, bank + 12) + (0x3ED - 640) * 16
    yield (
        wall + 10,
        struct.pack("<3H", 0xB354, 0xB365, 0xB354),
        struct.pack("<3H", 0xB352, 0xB365, 0xB353),
    )
    for x, y, old, new in edits():
        if list(COAST["views"](source, 8, x, y)) != [(37, 8, x, y)]:
            raise ValueError("Vista de Cinnabar divergente")
        yield (
            terrain(source, 37, 8)[2] + 2 * (y * 24 + x),
            struct.pack("<H", old),
            struct.pack("<H", new),
        )
    for n, x, y, old, new in ledges():
        width, height, grid = terrain(source, 0, n)
        if (width, height) != {30: (40, 80), 38: (140, 20)}[n]:
            raise ValueError("Dimensões da rota divergentes")
        yield grid + 2 * (y * width + x), struct.pack("<H", old), struct.pack("<H", new)
    if not migrate.endswith(ledge_table()):
        raise ValueError("Tabela dos saltos divergente")
    if TABLE + len(extension()) > FALL["GRID"]:
        raise ValueError("Tabela de Continue sem espaço")
    yield TABLE, bytes(len(extension())), extension()
    yield HOOK, call(PREVIOUS), call(ENTRY)
    if pointer(source, map_header(source, 19)) != LAYOUT or terrain(source, 0, 19)[
        :2
    ] != (40, 80):
        raise ValueError("Layout da Rota 104 divergente")
    yield DRAW, bytes.fromhex("137e9568"), border_call()
    for position, blob in ((ENTRY, migrate), (BORDER, border)):
        if not blob or len(blob) > (0x200 if position == ENTRY else 0x100):
            raise ValueError("Tamanho de rotina inválido")
        yield position, bytes(len(blob)), blob


def transform(data, migrate, border, reverse=False):
    target = bytearray(data)
    for pos, old, new in changes(data, migrate, border):
        if reverse:
            old, new = new, old
        if target[pos : pos + len(old)] != old:
            raise ValueError(f"Conteúdo divergente em {pos:#x}")
        target[pos : pos + len(old)] = new
    return bytes(target)


def routines(target, row):
    result = []
    for key, pos in (("continue", ENTRY), ("borda", BORDER)):
        blob = target[pos : pos + row[key + "_size"]]
        if sha(blob) != row[key + "_sha256"]:
            raise ValueError(f"Rotina divergente em {key}")
        result.append(blob)
    return result


def parent(target, ed):
    """Recupera o par #256 exato para as regressões das etapas anteriores."""
    row = json.loads((HERE / "manifest.json").read_bytes())[ed]
    source = transform(target, *routines(target, row), reverse=True)
    if sha(source) != row["parent_sha256"]:
        raise ValueError("A reconstrução do #256 divergiu")
    return source


def install(source, ed):
    data = json.loads((HERE / "manifest.json").read_bytes())[ed]
    patch = (HERE / f"{ed}.bps").read_bytes()
    if sha(source) != data["parent_sha256"] or sha(patch) != data["bps_sha256"]:
        raise ValueError(f"Base ou BPS incorreto em {ed}")
    target = apply(patch, source)
    if (
        sha(target) != data["rom_sha256"]
        or transform(source, *routines(target, data)) != target
    ):
        raise ValueError(f"Montagem divergente em {ed}")
    return target


def code(name):
    with TemporaryDirectory() as temp:
        obj = Path(temp) / "continue.o"
        binary = obj.with_suffix(".bin")
        subprocess.run(
            ["arm-none-eabi-as", "-o", obj, HERE / (name + ".s")], check=True
        )
        subprocess.run(
            ["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", obj, binary],
            check=True,
        )
        return binary.read_bytes() + (ledge_table() if name == "continue" else b"")


def build(folder, out):
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise ValueError("Escolha uma pasta de saída vazia")
    ref = json.loads((HERE.parent / "gen1-4-lavender-norte/manifest.json").read_bytes())
    migrate, border = code("continue"), code("borda")
    result = {}
    for ed in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        source = (folder / name).read_bytes()
        if sha(source) != ref[ed]["rom_sha256"]:
            raise ValueError(f"Use o arquivo de {ed} do #256")
        target = transform(source, migrate, border)
        patch = bps(source, target)
        if (
            apply(patch, source) != target
            or transform(target, migrate, border, True) != source
        ):
            raise ValueError(f"BPS divergente em {ed}")
        result[ed] = dict(
            parent_sha256=sha(source),
            rom_sha256=sha(target),
            bps_sha256=sha(patch),
            continue_size=len(migrate),
            borda_size=len(border),
            continue_sha256=sha(migrate),
            borda_sha256=sha(border),
        )
        (out / f"{ed}.bps").write_bytes(patch)
        (out / name).write_bytes(target)
    (out / "manifest.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    build(args.folder, args.out)
