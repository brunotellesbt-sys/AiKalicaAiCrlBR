"""Alinhar a enseada de Five Island com Sea 300 e fechar o deque de Vermilion."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack, pack_into, unpack_from
import sys, subprocess
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools/porymap"))
coast = run_path(str(HERE.parent / "gen1-4-divisas-mar/montar.py"))
common = coast["common"]
ROM = 0x08000000
EVENTS, CONTINUE, VIEW, END = 0x47AE00, 0x47B000, 0x47B400, 0x47BA00
ISLAND, COAST, WEST, SOUTH = (37, 16), (92, 90), (95, 80), (93, 0)
RIM = ((37, 50), (37, 51))
ROCK, WATER = 0x1643, 0x112B


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def cells():
    return {
        (37, 5): [(x, 31, 0x152B, 0x15CE) for x in (33, 34)],
        ISLAND: [(0, y, 0x11D9, ROCK) for y in range(7, 13)]
        + [(x, 19, ROCK, WATER) for x in (1, 7, 8, 9, 10)],
        WEST: [(x, 7, ROCK, WATER) for x in (15, 16)],
        COAST: [(x, 7, ROCK, WATER) for x in (4, 5)],
        SOUTH: [(x, 0, ROCK, WATER) for x in (7, 8, 15, 16)]
        + [(x, 0, WATER, ROCK) for x in range(19, 23)],
    }


# Deslocamentos da origem de cada vizinho em relação a Five Island.
ORIGINS = {
    COAST: (-8, 12),
    SOUTH: (-19, 20),
    (93, 1): (5, 20),
    (93, 4): (5, 22),
    (92, 52): (8, -36),
}


def prepare(raw):
    from campanha import Campaign, pointer

    game = Campaign(raw)
    buf = bytearray(raw)
    if any(raw[EVENTS:END]):
        raise ValueError("Reserva da Ilha 5 ocupada")
    # Fazer a última linha da costa coincidir com a da ilha.
    for k, target, sign in [(ISLAND, COAST, 1), (COAST, ISLAND, -1)]:
        header = pointer(raw, game.headers[k] + 12)
        links = pointer(raw, header + 4)
        i = next(
            i
            for i, e in enumerate(game.map(k)["connections"])
            if e["map"] == game.ids[target]
        )
        off = links + 12 * i + 4
        if unpack_from("<i", raw, off)[0] != 9 * sign:
            raise ValueError(k)
        pack_into("<i", buf, off, 12 * sign)

    def events(k):
        p = pointer(raw, game.headers[k] + 4)
        n = raw[p]
        a = pointer(raw, p + 4) if n else 0
        return raw[p : p + 20], raw[a : a + n * 24]

    # Os clones nativos apontam para os mesmos eventos 4 e 5 da ilha.
    # Preservar os IDs locais dos eventos já existentes e seus scripts.
    if pointer(raw, pointer(raw, game.headers[ISLAND] + 4) + 4) + 3 * 24 != 0x12BD10C:
        raise ValueError("Eventos da ilha mudaram")
    source = events(COAST)[1]
    cursor = EVENTS
    for k, (dx, dy) in ORIGINS.items():
        header, objects = events(k)
        if k == COAST:
            objects = b""
        for i in (0, 1):
            entry = bytearray(source[24 * i : 24 * i + 24])
            if (
                entry[3] != 255
                or entry[8] != 4 + i
                or entry[12:16] != bytes([16, 0, 37, 0])
            ):
                raise ValueError("Clone divergente")
            entry[0] = len(objects) // 24 + 1
            pack_into("<hh", entry, 4, (8 if i == 0 else 4) - dx, 17 + i - dy)
            objects += entry
        block = (
            bytes([len(objects) // 24])
            + header[1:4]
            + pack("<I", ROM + cursor + 20)
            + header[8:]
            + objects
        )
        pack_into("<I", buf, game.headers[k] + 4, ROM + cursor)
        buf[cursor : cursor + len(block)] = block
        cursor += len(block)
    if cursor > CONTINUE:
        raise ValueError("Eventos excedem a reserva")
    return bytes(buf)


def window_code():
    with TemporaryDirectory() as tmp:

        def tool(cmd, *args):
            subprocess.run(["arm-none-eabi-" + cmd, *args], cwd=tmp, check=True)

        tmp = Path(tmp)
        asm = (HERE.parent / "gen1-4-divisas-mar/canto.s").read_text()
        (tmp / "canto.s").write_text(
            asm.replace("0x084f3b51", hex(ROM + coast["CODE"] + 1))
        )
        tool(
            "gcc",
            "-mcpu=arm7tdmi",
            "-Os",
            "-mthumb",
            "-ffreestanding",
            "-c",
            HERE / "vista.c",
            "-o",
            "vista.o",
        )
        tool("as", "canto.s", "-o", "canto.o")
        tool(
            "ld",
            "-e",
            "corner",
            f"-Ttext={hex(ROM+VIEW)}",
            "canto.o",
            "vista.o",
            "-o",
            "vista.elf",
        )
        tool("objcopy", "-O", "binary", "-j", ".text", "vista.elf", "vista.bin")
        return (tmp / "vista.bin").read_bytes()


def finish(raw):
    from campanha import Campaign, pointer

    game = Campaign(raw)
    buf = bytearray(raw)
    if pointer(raw, game.layouts[636] + 12) != 0x13BFB08:
        raise ValueError("Grade da ilha mudou")
    points = coast["bands"](game)
    start, end = coast["TABLE"], 0x47A400
    table = pack("<I", len(points)) + b"".join(
        pack("<4B", y + 7, x + 7, n, g) for (g, n), x, y in sorted(points)
    )
    print(len(points), "projeções")
    if len(table) > end - start or any(raw[coast["END"] : end]):
        raise ValueError("Projeção sem espaço")
    buf[start:end] = table.ljust(end - start, b"\0")
    hook = run_path(str(HERE.parent / "gen1-4-praias/hooks.py"))["compile_hook"]
    call = common["call"]
    for site, old, addr, limit, code in [
        (0x46E036, 0x47AC00, CONTINUE, VIEW, hook(0, 0x47AC00, HERE / "continuar.c")),
        (coast["SITE"], coast["CODE"], VIEW, END, window_code()),
    ]:
        if addr + len(code) > limit or raw[site : site + 4] != call(old, site):
            raise ValueError(hex(site))
        buf[addr : addr + len(code)] = code
        buf[site : site + 4] = call(addr, site)
    return bytes(buf)


def build(base, out):
    import migrar
    from campanha import Campaign
    from aplicar_edicoes import patch

    source = migrar.pair(base)
    ref = json.loads(
        (HERE.parent / "gen1-4-acabamento-portos/manifest.json").read_bytes()
    )
    if any(
        sha256(raw).hexdigest() != ref[ed]["rom_sha256"] for ed, raw in source.items()
    ):
        raise ValueError("Usar o par do PR 317")
    banks = {ed: prepare(raw) for ed, raw in source.items()}
    game = Campaign(banks["Normal"])
    with TemporaryDirectory() as temp:
        before, editor, after = [Path(temp) / k for k in ("antes", "editor", "depois")]
        migrar.export(before, source)
        migrar.export(editor, banks)
        paths = {coast["border"](editor, game, k) for k in RIM}
        for k, rows in cells().items():
            lid = game.lids[k]
            common["edit"](editor, lid, game.names[k], rows)
            paths.add(f"data/layouts/J{lid}/map.bin")
        final = {ed: finish(patch(raw, editor, paths)) for ed, raw in banks.items()}
        migrar.export(after, final)
        if diff := migrar.differences(after, editor):
            raise ValueError(diff)
        migrar.save_pair(out, source, final, migrar.differences(before, after), after)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
