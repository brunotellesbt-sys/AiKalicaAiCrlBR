"""A 32ª origem reutiliza as visitas de Oak e a família de Kanto."""

from pathlib import Path
from struct import pack, pack_into
from runpy import run_path
from tempfile import TemporaryDirectory
from subprocess import run

from build_gen1_4_good_rod import EventScripts, address, half, RESULT
from mapa import pointer
from nadadores import encode

HERE = Path(__file__).resolve().parent
call = run_path(str(HERE.parent / "gen1-4-foz/hooks.py"))["call"]
CODE = 0x51AF00
START, END = 0x1331500, 0x1331D00
TABLE = 0x153F000
ROOM = (96, 108)
BED = (96, 109)
LID = 170


def assemble(src):
    with TemporaryDirectory() as tmp:
        run(["arm-none-eabi-as", HERE / src, "-o", "a.o"], cwd=tmp, check=True)
        run(
            ["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", "a.o", "a.bin"],
            cwd=tmp,
            check=True,
        )
        return (Path(tmp) / "a.bin").read_bytes()


def install(game, out):
    cursor = START
    if (
        any(out[START:END])
        or any(out[CODE : CODE + 256])
        or any(out[TABLE + 432 : TABLE + 440])
    ):
        raise ValueError("Reservas de Circuit Town")

    def put(block):
        nonlocal cursor
        p = cursor
        cursor += (len(block) + 3) & ~3
        if cursor > END:
            raise ValueError("Limite da origem 32")
        out[p : p + len(block)] = block
        return p

    def change(pos, old, new):
        if out[pos : pos + len(old)] != old or len(old) != len(new):
            raise ValueError(hex(pos))
        out[pos : pos + len(new)] = new

    code = assemble("inicio.s")
    out[CODE : CODE + len(code)] = code
    # O índice 9 já é Knot. Converter só a décima opção da lista de Kanto.
    menu = put(
        out[0x108B044 : 0x108B044 + 72]
        + address(put(encode("Circuit Town")))
        + bytes(4)
    )
    change(0x108A23C, address(0x108B044) + half(9), address(menu) + half(10))
    change(0x3E94FD, b"\x03", b"\x02")
    s = EventScripts(cursor)
    s.eq(0x40FD, 1, "kanto")
    s.jump("05", "normal")
    s.label("kanto")
    s.eq(RESULT, 9, "circuit")
    s.label("normal")
    s.raw("19 08 80 0d 80")
    s.jump("05", 0x3E9519)
    s.label("circuit")
    s.raw("16 08 80 1f 00")  # VAR_0x8008 = 31, base zero
    s.raw("85 00")
    s.jump("", "cidade")
    s.jump("05", 0x3E951C)
    s.text("cidade", "CIRCUIT TOWN")
    change(0x3E9514, bytes.fromhex("1908800d80"), b"\x05" + address(put(s.resolve())))
    change(0x171F90, half(0x220F), half(0x221F))

    # As 31 linhas anteriores continuam com os mesmos IDs de mapa e de save.
    for old, row, refs in [
        (
            0x89FE4C,
            pack("<5HBx", 0x6062, 3, 12, 4, 12, 0),
            (0x171E94, 0x171EC8, 0x1720A8, 0x172138, 0x17223C, 0x1723C8, 0x1724A8),
        ),
        (
            0x8A9E7C,
            pack("<4H3Bx", 0x6068, 0x606C, 0x606D, 43, 2, 2, 0),
            (
                0x174B28,
                0x174B94,
                0x174C1C,
                0x174CAC,
                0x174D38,
                0x174E64,
                0x174F48,
                0x174FD0,
            ),
        ),
    ]:
        new = put(out[old : old + 31 * 12] + row)
        for ref in refs:
            change(ref, address(old), address(new))
    for p in (
        0x171E78,
        0x171EA8,
        0x172054,
        0x1720CA,
        0x17215C,
        0x172354,
        0x172378,
        0x174B0E,
        0x174B42,
        0x174BA4,
        0x174BB2,
        0x174BC6,
        0x174C74,
        0x174CE6,
        0x174D56,
        0x174E94,
        0x174F1E,
        0x174F64,
    ):
        if not 0x28 <= out[p + 1] <= 0x2F:
            raise ValueError(hex(p))
        change(p, b"\x1e", b"\x1f")
    for p, old in [
        (0x171EF0, "acf7d6fa"),
        (0x172284, "acf70cf9"),
        (0x1723EC, "acf758f8"),
    ]:
        change(p, bytes.fromhex(old), call(CODE, p))
    change(0x17219A, half(0x002B, 0x0002), call(CODE + 32, 0x17219A))
    # Atlas e SAVE usam a mesma chave municipal para o quarto e a sala.
    for site, src in [(0x4EC38A, 9), (0x4EC3A8, 107), (0x4EC3CA, 107)]:
        change(site, bytes([src]), bytes([src + 2]))

    # Um apartamento alternativo só para a família escolhida. O 3F normal
    # conserva as pessoas, a planta e a ligação com o 2F do #343.
    def header(k):
        a = game.headers[k]
        return bytearray(out[a : a + 28])

    def publish(k, head, events):
        head[4:8] = address(put(events))
        head[20] = 125
        pack_into("<I", out, TABLE + k[1] * 4, 0x08000000 + put(head))

    def warp(x, y, k, index):
        return pack("<hhBBBB", x, y, 0, index, k[1], k[0])

    def copy(pos, n):
        p = pointer(out, pos)
        return bytearray(out[p : p + n])

    bed = header((79, 0))
    events = copy(game.headers[79, 0] + 4, 20)
    events[8:12] = address(put(warp(10, 2, (96, 104), 1)))
    publish(BED, bed, events)

    if LID in game.layouts:
        raise ValueError("Planta já utilizada")
    room = header((96, 104))
    layout = copy(game.headers[96, 104], 28)
    layout[12:16] = address(put(copy(game.layouts[435] + 12, 14 * 9 * 2)))
    room[:4] = address(put(layout))
    room[18:20] = half(LID)
    slot = pointer(out, 0x9B5EC) + (LID - 1) * 4
    out[slot : slot + 4] = room[:4]
    room[8:12] = header((80, 0))[8:12]
    h = pointer(out, game.headers[80, 0] + 4)
    actors = copy(h + 4, 4 * 24)
    for i, (x, y) in enumerate([(12, 4), (9, 7), (3, 4), (3, 5)]):
        pack_into("<hh", actors, i * 24 + 4, x, y)
    # A escada é ao norte. Antes do inicial o evento manda voltar ao sul.
    block = bytearray(out[0x3E888C:0x3E88A4])
    block[13:17] = address(cursor + 22)
    block[22] = 8
    trigger = copy(h + 12, 16)
    trigger[:4] = half(1, 2)
    trigger[12:16] = address(put(block))
    warps = warp(1, 1, (96, 103), 1) + warp(12, 1, BED, 0)
    events = (
        bytes([4, 2, 1, 0])
        + address(put(actors))
        + address(put(warps))
        + address(put(trigger))
        + bytes(4)
    )
    publish(ROOM, room, events)
