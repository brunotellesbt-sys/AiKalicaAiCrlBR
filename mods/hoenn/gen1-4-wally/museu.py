"""Fallarbor. Usar os recursos nativos de Cinnabar em uma sala independente."""

from pathlib import Path
from runpy import run_path
from struct import iter_unpack, pack, pack_into, unpack_from
from functools import lru_cache

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
START = 0x38F4AC
ART = 0x11C0374
SHEET = ART + 0x4000
COLORS = SHEET + 0x2000
ATTR = COLORS + 0x200
BANK = ATTR + 0x400
ROOM = 871
GIFT = 0x1054
AUGURITE = 795


def ref(offset):
    return pack("<I", 0x8000000 + offset)


def scripts(addr, encode):
    api = run_path(str(ROOT / "tools/hoenn/build_gen1_4_good_rod.py"))
    s = api["EventScripts"](addr)

    def ask(label, decline):
        s.jump("0f 00", label)
        s.raw("09 05 68")
        s.eq(0x800D, 0, decline)

    s.label("header")
    s.jump("02", "onFrame")
    s.raw("00")
    s.label("onFrame")
    s.jump("01 40 00 00", "admit")
    s.raw("00 00")
    s.label("admit")
    s.raw("69 16 01 40 01 00")
    ask("ticket", "leave")
    s.raw("92 64 00 00 00 00")
    s.eq(0x800D, 0, "short")
    s.raw("91 64 00 00 00 00")
    s.message("welcome")
    s.raw("6b 02")
    s.label("short")
    s.message("funds")
    s.label("leave")
    s.raw("39 00 0d ff 06 00 17 00 27 6b 02")
    s.label("clerk")
    s.raw("6a 5a")
    s.message("welcome")
    s.raw("6c 02")
    s.label("guide")
    s.raw("6a 5a")
    ask("question", "later")
    s.message("story")
    s.raw(b"\x2b" + pack("<H", GIFT))
    s.jump("06 01", "tip")
    s.message("present")
    s.raw(
        b"\x1a\x00\x80" + pack("<H", AUGURITE) + bytes.fromhex("1a 01 80 01 00 09 00")
    )
    s.eq(0x800D, 0, "full")
    s.raw(b"\x29" + pack("<H", GIFT))
    for label in ("tip", "full", "later"):
        s.label(label)
        s.message(label + "Text")
        s.raw("6c 02")
    for label, msg in {
        "ticket": "FALLARBOR MUSEUM/Admission is 100. Come in?",
        "funds": "You need 100 for a ticket./Come back anytime!",
        "welcome": "Welcome! Our researcher studies/the stone axes of HISUI.",
        "question": "Want to hear an old story/about SCYTHER and KLEAVOR?",
        "story": (
            "Long ago in HISUI, people found/deep cuts in the oldest trees."
            "~They knew the fine marks left/by the blades of SCYTHER."
            "~But these cuts were wide,/as if made by a stone axe."
            "~Then they found a black mineral/at the foot of a cliff."
            "~When a SCYTHER touched it,/its blades became mighty axes."
            "~It had evolved into KLEAVOR!/It cut the bark to mark its land."
        ),
        "present": "This piece of BLACK AUGURITE/is yours to study.",
        "tipText": "Use BLACK AUGURITE on SCYTHER/to see it evolve into KLEAVOR.",
        "fullText": "Make room in your BAG and come/back for the stone.",
        "laterText": "The story can wait./Enjoy the exhibits!",
    }.items():
        s.label(label)
        s.raw(encode(msg))
    return s.resolve(), s.labels


def exterior(buf, game):
    from mapa import pointer
    from bancos import unpack_tiles

    # Cada mapa carrega um único banco secundário. Clonar o de Fallarbor
    # para não trocar paletas, metatiles ou colisões nas rotas adjacentes.
    city = game.layouts[14]
    base = pointer(buf, city + 20)
    src = pointer(buf, game.layouts[489] + 20)
    assert base == 0x10B8FA8 and src == 0x10B8180
    if any(buf[ART : BANK + 24]):
        raise ValueError("Reserva de gráficos ocupada")

    def chunk(at, n):
        return buf[at : at + n]

    tiles = bytearray(unpack_tiles(buf, pointer(buf, base + 4)))
    colors = chunk(pointer(buf, base + 8), 512)
    blocks = chunk(pointer(buf, base + 12), 8192)
    attr = chunk(pointer(buf, base + 16), 1024)
    lab = unpack_tiles(buf, pointer(buf, src + 4))
    # Dois tons da fachada e as janelas, sem a areia ao fundo.
    primary = pointer(buf, game.layouts[489] + 16)
    for old, new in ((9, 10), (2, 12)):
        bank = primary if old < 7 else src
        colors[32 * new : 32 * new + 32] = chunk(pointer(buf, bank + 8) + 32 * old, 32)
    used = set()
    for lid in (14, 29, 30):
        from mapa import terrain

        _, _, grid, border, *_ = terrain(buf, game.layouts[lid])
        for (v,) in iter_unpack("<H", grid + border):
            m = (v & 1023) - 512
            if m >= 0:
                used.update(x & 1023 for x in unpack_from("<8H", blocks, 16 * m))
    slots = iter(i for i in range(959, 511, -1) if i not in used)

    @lru_cache(None)
    def reserve(tile, pal):
        assert 640 <= tile < 1024
        target = next(slots)
        block = lab[(tile - 640) * 32 : (tile - 639) * 32]
        if pal == 3:
            # Paletas 2 e 3 compartilham a moldura cinza. O azul do vidro
            # vem da cor 15 da paleta 2. Manter o índice transparente 0.
            colors = (0, 1, 2, 3, 4, 5, 6, 7, 10, 9, 1, 2, 15, 15, 7, 4)
            block = bytes(colors[v & 15] | (colors[v >> 4] << 4) for v in block)
        tiles[(target - 512) * 32 : (target - 511) * 32] = block
        return target

    # A porta usa a mesma paleta da moldura do laboratório, com suas
    # cores mapeadas para o índice da fachada mais próximo.
    def convert(el):
        pal = el >> 12
        return (
            ({9: 10, 2: 12, 3: 12}[pal] << 12) | (el & 0xC00) | reserve(el & 1023, pal)
        )

    ground = unpack_from("<4H", blocks, (0x279 - 512) * 16)
    grid = pointer(buf, game.layouts[489] + 12)
    for k in range(28):
        origin = (
            unpack_from("<H", buf, grid + 2 * ((6 + k // 7) * 24 + 5 + k % 7))[0] & 1023
        )
        parts = unpack_from("<8H", buf, pointer(buf, src + 12) + (origin - 640) * 16)
        back = tuple(map(convert, parts[:4])) if origin in (0x2AE, 0x2AF) else ground
        pack_into("<8H", blocks, (0x180 + k) * 16, *back, *map(convert, parts[4:]))
        pack_into(
            "<H", attr, (0x180 + k) * 2, 0x1069 if k == 24 else 0x1000 if k >= 21 else 0
        )
    # A borda superior é a metade interna dos dois cantos do telhado.
    edge = unpack_from("<8H", blocks, 0)
    pack_into("<8H", blocks, 0x19C * 16, *[edge[i] for i in (1, 1, 3, 3, 5, 5, 7, 7)])
    pack_into("<H", attr, 0x19C * 2, 0)
    # Fechar a margem sul das lagoas com o contorno da margem norte.
    # Manter água animada e comportamento surfável dos blocos originais.
    general = pointer(buf, city + 16)
    for i, original in enumerate((0x180, 0x189, 0x181), 0x19D):
        parts = unpack_from("<8H", buf, pointer(buf, general + 12) + original * 16)
        edge = [parts[j] ^ 0x800 if parts[j] else 0 for j in (6, 7, 4, 5)]
        pack_into("<8H", blocks, i * 16, *parts[:4], *edge)
        behavior = pointer(buf, general + 16) + 2 * original
        attr[i * 2 : i * 2 + 2] = chunk(behavior, 2)
    for pos, data in ((ART, tiles), (COLORS, colors), (SHEET, blocks), (ATTR, attr)):
        buf[pos : pos + len(data)] = data
    buf[BANK : BANK + 24] = (
        b"\0"
        + buf[base + 1 : base + 4]
        + ref(ART)
        + ref(COLORS)
        + ref(SHEET)
        + ref(ATTR)
        + buf[base + 20 : base + 24]
    )
    for lid in (14, 30):
        start = game.layouts[lid] + 20
        assert pointer(buf, start) == base
        buf[start : start + 4] = ref(BANK)


def prepare(data, encode):
    from mapa import pointer
    from campanha import Campaign

    game = Campaign(data)
    buf = bytearray(data)
    exterior(buf, game)
    if ROOM in game.layouts or any(buf[START : START + 0x1800]):
        raise ValueError("Conferir a reserva do museu")
    cursor = START

    def add(blob):
        nonlocal cursor
        pos = cursor
        cursor += (len(blob) + 3) & ~3
        assert cursor <= START + 0x1800
        buf[pos : pos + len(blob)] = blob
        return pos

    group = pointer(data, 0x1516C90 + 96 * 4)
    assert group == 0x4E6500
    table = add(data[group : group + 44] + bytes(4))
    code, labels = scripts(cursor, encode)
    add(code)
    city = game.headers[0, 13]
    events = pointer(data, city + 4)
    count = data[events + 1]
    warps = pointer(data, events + 8)
    assert count == 6
    buf[events + 1] += 1
    buf[events + 8 : events + 12] = ref(
        add(data[warps : warps + 8 * count] + pack("<hhBBBB", 6, 22, 0, 1, 11, 96))
    )
    # Sala própria, com o piso e as vitrines de Cinnabar. A base é
    # preparada primeiro e os detalhes são compostos no Porymap.
    base = game.layouts[605]
    floor = add(pack("<99H", *([0x3081] * 99)))
    layout = add(
        pack("<II", 9, 11)
        + data[base + 8 : base + 12]
        + ref(floor)
        + data[base + 16 : base + 28]
    )
    entry = pointer(buf, 0x9B5EC) + 4 * (ROOM - 1)
    buf[entry : entry + 4] = ref(layout)

    def actor(local, gfx, x, y, label):
        return pack(
            "<BHBhhBBBxHHIHxx",
            local,
            gfx,
            0,
            x,
            y,
            3,
            10 if label == "clerk" else 8,
            0,
            0,
            0,
            0x8000000 + labels[label],
            0,
        )

    people = add(actor(1, 23, 2, 8, "clerk") + actor(2, 282, 6, 4, "guide"))
    exits = add(b"".join(pack("<hhBBBB", x, 9, 3, count, 13, 0) for x in (3, 4, 5)))
    events = add(bytes([2, 3, 0, 0]) + ref(people) + ref(exits) + bytes(8))
    lab = game.headers[46, 1]
    head = add(
        ref(layout)
        + ref(events)
        + ref(labels["header"])
        + bytes(4)
        + data[lab + 16 : lab + 18]
        + pack("<H", ROOM)
        + bytes([4])
        + data[lab + 21 : lab + 28]
    )
    buf[table + 44 : table + 48] = ref(head)
    pack_into("<I", buf, 0x1516C90 + 96 * 4, 0x8000000 + table)
    owners = pointer(data, 0x89F928)
    buf[0x89F928:0x89F930] = ref(
        add(data[owners : owners + 22] + pack("<H", 4))
    ) + pack("<I", 12)
    return bytes(buf)
