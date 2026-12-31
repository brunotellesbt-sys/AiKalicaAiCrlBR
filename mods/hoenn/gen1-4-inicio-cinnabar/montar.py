"""Origem 33 de Kanto. A casa J489 já existe e a costa não muda."""

from pathlib import Path
from runpy import run_path
from struct import pack, pack_into, unpack_from
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / p) for p in ("tools/hoenn", "tools/porymap")]
from build_gen1_4_good_rod import EventScripts, RESULT, address, half

transform = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))["transform"]
encode = run_path(str(HERE.parent / "gen1-4-dialogos-ingles/montar.py"))["encode"]
BASE = HERE.parent / "gen1-4-area-385/manifest.json"
OLD = 0x1331724
NEW = 0x1331AC0
GROUP = 0x153F000
REFS = (0x174B28, 0x174B94, 0x174C1C, 0x174CAC, 0x174D38, 0x174E64, 0x174F48, 0x174FD0)
LIMITS = (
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
)


def install(data, edition):
    return transform(data, edition, False, HERE)


def parent(data, edition):
    return transform(data, edition, True, HERE)


def patch(data):
    out = bytearray(data)

    def change(p, old, new):
        if data[p : p + len(old)] != old or len(old) != len(new):
            raise ValueError(f"Outra versão em {p:#x}")
        out[p : p + len(new)] = new

    def put(payload):
        nonlocal cursor
        pos = cursor
        cursor += (len(payload) + 3) & ~3
        if cursor > end:
            raise ValueError("Limite da área reservada a origens")
        out[pos : pos + len(payload)] = payload
        return pos

    # Prolongar a tabela de chegada no intervalo da antiga tabela de casas.
    # A cópia das 32 casas cabe no fim da reserva de Circuit, sem deslocar mapas.
    cursor, end = NEW, 0x1331D00
    if any(data[cursor:end]) or any(data[GROUP + 440 : GROUP + 448]):
        raise ValueError("Reserva ocupada")
    put(data[OLD : OLD + 384] + pack("<4H3Bx", 0x6035, 0x606E, 0x606F, 31, 2, 2, 0))
    for ref in REFS:
        change(ref, address(OLD), address(NEW))
    for pos in LIMITS:
        if not 0x28 <= data[pos + 1] <= 0x2F:
            raise ValueError(hex(pos))
        change(pos, b"\x1f", b"\x20")
    change(0x171F90, half(0x221F), half(0x2220))
    change(0x174C44, half(0x231E), half(0x2320))  # CanChooseCity
    # Os dois desvios do #344 usam BLO em vez de BNE. As origens válidas
    # a partir da 32 usam o professor e a mãe de Kanto, como Viridian.
    for site, cmp in [(0x51AF08, 0x2820), (0x51AF20, 0x2D20)]:
        change(site, half(cmp, 0xD100), half(cmp, 0xD300))

    # Grade 6 x 2. O último item faz o mesmo que B, sem indexar Sevii.
    for pos, old, short in (
        (0x1331500, "Circuit Town", "Circuit"),
        (0x1331595, "CIRCUIT TOWN", "CIRCUIT"),
    ):
        change(pos, encode(old), encode(short).ljust(len(old), b"\xff"))
    items = b"".join(
        address(put(encode(s) + b"\xff")) + bytes(4) for s in ("Cinnabar", "Back")
    )
    menu = put(data[0x1331510:0x1331560] + items)
    change(0x108A23C, address(0x1331510) + half(10), address(menu) + half(12))
    s = EventScripts(cursor)
    s.eq(RESULT, 11, 0x3E953D)
    s.eq(RESULT, 10, "island")
    s.jump("05", 0x1331570)
    s.label("island")
    s.raw("16 08 80 20 00 85 00")
    s.jump("", "city")
    s.jump("05", 0x3E951C)
    s.text("city", "CINNABAR")
    change(0x1331567, address(0x1331570), address(put(s.resolve())))

    cursor, end = OLD, OLD + 384
    out[cursor:end] = bytes(end - cursor)
    put(pack("<5HBx", 0x2508, 12, 5, 13, 5, 0))

    def copy_at(site, size):
        loc = unpack_from("<I", data, site)[0] - 0x08000000
        return bytearray(data[loc : loc + size])

    def events(head):
        return copy_at(head + 4, 20)

    def publish(slot, head, ev):
        header = bytearray(data[head : head + 28])
        header[4:8] = address(put(ev))
        header[20] = 96
        if slot == 110:
            # Conservar o carregamento da revanche de Blaine e dos visitantes.
            header[8:12] = address(
                put(data[0x1544200:0x1544205] + data[0x3E945E:0x3E9464])
            )
        change(GROUP + slot * 4, bytes(4), address(put(header)))

    # Reutilizar os dois layouts de Viridian e os scripts de Oak. A porta
    # física 96.53 só recebe esta sala quando a origem é Cinnabar.
    room, bed, house = 0x150DF6C, 0x150DDC8, 0x1540F88
    bedroom = events(bed)
    bedroom[8:12] = address(put(pack("<hhBBH", 10, 2, 3, 2, 0x6035)))
    publish(111, bed, bedroom)

    living = events(room)
    warps = copy_at_pointer(data, living, 8, 32)
    for i in range(4):
        warps[8 * i + 5 : 8 * i + 8] = bytes((0, 111, 96) if i == 2 else (6, 8, 37))
    living[8:12] = address(put(warps))
    actors = copy_at_pointer(data, living, 4, 96)
    neighbors = copy_at_pointer(data, events(house), 4, 48)
    for i, (x, y) in enumerate(((10, 5), (2, 4))):
        neighbors[24 * i] = 5 + i
        pack_into("<hh", neighbors, 24 * i + 4, x, y)
    living[0] = 6
    living[4:8] = address(put(actors + neighbors))
    publish(110, room, living)
    return bytes(out)


def copy_at_pointer(data, event, offset, length):
    pos = unpack_from("<I", event, offset)[0] - 0x08000000
    return bytearray(data[pos : pos + length])


if __name__ == "__main__":
    build = run_path(str(ROOT / "tools/hoenn/build_gen1_4_reversible.py"))["build_pair"]
    build(Path(sys.argv[1]), Path(sys.argv[2]), BASE, patch, {})
