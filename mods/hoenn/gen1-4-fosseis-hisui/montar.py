"""Fósseis de Hisui para a Gen 1–4. Sem distribuição de itens nesta camada."""
from pathlib import Path
from runpy import run_path
from struct import pack, pack_into, unpack_from
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-familias-385"
previous = run_path(str(BASE / "montar.py"))
call, transform = previous["call"], previous["transform"]
icon = run_path(str(HERE / "icones.py"))["icon"]
ROM, ITEMS, STAGES = 0x08000000, 0x89379C, 0x8EF034
MENU, MENU_END = 0x4E94B0, 0x4E9800
ART, ART_END = 0x4E9BE0, 0x4E9F80
# As quatro entradas vazias após HM04. Surf, Dive, Waterfall e Fly usam 682 a 685.
FIRST = 686
# A região é uma reserva para a futura entrega. Nenhum NPC, loja ou coordenada é criado.
FOSSILS = (
    ("Mane", "Kanto", 993, "Growlithe", "A curled mane\nsealed in ash.\nStill warm."),
    ("Husk", "Kanto", 995, "Voltorb", "Tree rings line\nthe inside of a\nwooden shell."),
    ("Barb", "Hoenn", 998, "Qwilfish", "A poison barb\ntrapped in a slab\nof deep-sea rock."),
    ("Talon", "Hoenn", 999, "Sneasel", "A curved talon.\nIts tip can still\ncut through ice."),
)
OLD_COUNT = 15


def install(data, edition):
    return transform(data, edition, False, HERE)


def parent(data, edition):
    return transform(data, edition, True, HERE)


def text(value):
    chars = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz", range(187, 239)))
    chars.update({" ": 0, ".": 0xAD, "-": 0xAE, "\n": 0xFE})
    return bytes(chars[c] for c in value) + b"\xff"


def museum(data, out):
    # JourneyFossilMenu mantém o índice original em r4. As entradas antigas
    # passam pelo filtro nativo. As novas só aparecem com o fóssil na mochila.
    code = pack("<10H3I",
                0x2C0F, 0xD304,              # cmp r4, #15 / blo original
                0x4803, 0x1900, 0x2101,      # r0 = FIRST - 15 + r4, r1 = 1
                0x4B03, 0x4718,              # bx CheckBagHasItem
                0x4B03, 0x4718, 0,           # bx JourneySpeciesAllowed
                FIRST - OLD_COUNT, 0x08167CA5, 0x08179689)
    # Identificar as formas na lista do cientista sem alterar os nomes globais.
    labels = MENU + 60
    code += pack("<10H2I",
                 0x2C0F, 0xD304,             # cmp r4, #15 / blo original
                 0x200C, 0x4360, 0x4902,     # r0 = r4 * 12, r1 = base dos nomes
                 0x1840, 0x4770,             # adds r0, r0, r1 / bx lr
                 0x4B02, 0x4718, 0,          # bx GetSpeciesName
                 ROM + labels - 12 * OLD_COUNT, 0x081C76A9)
    code += b"".join(text(name + "-H").ljust(12, b"\0") for _, _, _, name, _ in FOSSILS)
    # Copiar as 15 receitas sem tocar na tabela compartilhada com outros eventos.
    species = MENU + len(code)
    code += data[0x8A9C90:0x8A9CAE] + b"".join(pack("<H", f[2]) for f in FOSSILS) + b"\0\0"
    recipes = MENU + len(code)
    code += data[0x8A9D44:0x8A9DBC]
    code += b"".join(pack("<HHI", f[2], FIRST + i, 0) for i, f in enumerate(FOSSILS))
    count = OLD_COUNT + len(FOSSILS)
    for pos, expected, new in (
        (0x1746B2, b"\x78", bytes([count * 8])),
        (0x1746CE, bytes.fromhex("04f0dbff"), call(MENU, 0x1746CE)),
        (0x1746E2, bytes.fromhex("52f0e1ff"), call(MENU + 32, 0x1746E2)),
        (0x174702, b"\x0f", bytes([count])),
        (0x17473C, pack("<I", 0x088A9C90), pack("<I", ROM + species)),
        (0x174878, b"\x0e", bytes([count - 1])),
        (0x174910, pack("<I", 0x088A9D10), pack("<I", ROM + recipes - 52)),
    ):
        if not data.startswith(expected, pos):
            raise ValueError(f"Museu divergente em {pos:#x}")
        out[pos:pos + len(expected)] = new
    return bytearray(code)


def patch(data):
    if any(data[MENU:MENU_END]) or any(data[ART:ART_END]):
        raise ValueError("Espaço dos fósseis ocupado")
    out = bytearray(data)
    body = museum(data, out)
    art = bytearray()
    for i, (name, _, _, _, description) in enumerate(FOSSILS):
        offset = ITEMS + 48 * (FIRST + i)
        if any(data[offset:offset + 48]):
            raise ValueError(f"Item {FIRST+i} já em uso")
        # Mesmos campos de uso, bolso, preço e descarte do Helix Fossil.
        template = ITEMS + 48 * 165
        out[offset:offset+48] = data[template:template+48]
        pic, palette = icon(name)
        target, start = (art, ART) if i < 3 else (body, MENU)
        pointer = ROM + start + len(target)
        target += pic + palette
        pack_into("<II", out, offset + 36, pointer, pointer + len(pic))
    for i, (name, _, _, _, description) in enumerate(FOSSILS):
        for field, value in ((20, name + " Fossil"), (12, description)):
            pack_into("<I", out, ITEMS + 48 * (FIRST+i) + field, ROM + MENU + len(body))
            body += text(value)
    if len(body) > MENU_END - MENU or len(art) > ART_END - ART:
        raise ValueError(f"Blocos de fósseis excedidos ({len(body)}, {len(art)})")
    out[MENU:MENU+len(body)] = body
    out[ART:ART+len(art)] = art

    # Todas as chaves da tabela selvagem, inclusive as de estágios avançados.
    # Qwilfish comum não evolui. A fase tardia precisa continuar sorteando a forma comum.
    for key in range(1, 494):
        pos = STAGES + 56 * key
        base, = unpack_from("<H", data, pos)
        if base not in (58, 100, 211, 215):
            continue
        adult = {58: 59, 100: 101, 211: 211, 215: 461}[base]
        for stage, kept in enumerate((base, adult, adult)):
            start = pos + 6 + 16 * stage
            old = unpack_from("<8H", data, start)
            if kept not in old and not (base == 211 and old[0] == 904):
                raise ValueError(f"Família divergente em {key}")
            out[pos+2+stage] = 1
            pack_into("<H14x", out, start, kept)
    return bytes(out)


if __name__ == "__main__":
    build = run_path(str(ROOT / "tools/hoenn/build_gen1_4_reversible.py"))["build_pair"]
    build(Path(sys.argv[1]), Path(sys.argv[2]), BASE / "manifest.json", patch, {})
