"""Montar o par Gen 1–4 do canal sobre o guia de insígnias."""

import argparse
import json
import subprocess
import sys
from pathlib import Path
from runpy import run_path
from struct import pack, unpack_from
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools/hoenn"))
from build_gen1_4_good_rod import address, apply, bps, map_header, pointer, sha

F = run_path(str(HERE / "terreno.py"))
H = run_path(str(HERE / "hooks.py"))
call = H["call"]
PARENT = json.loads((HERE.parent / "gen1-4-guia-insignias/manifest.json").read_bytes())
DATA = 0x4DD74C


def lz77(art):
    # Formato de VRAM da GBA. Distância mínima de dois bytes.
    blob = bytearray(pack("<I", (len(art) << 8) | 0x10))
    i = 0
    while i < len(art):
        at = len(blob)
        blob.append(0)
        for bit in range(7, -1, -1):
            if i == len(art):
                break
            for n in range(min(18, len(art) - i), 2, -1):
                found = art.rfind(art[i : i + n], max(0, i - 4096), i)
                if found >= 0:
                    blob[at] |= 1 << bit
                    blob.extend(pack(">H", ((n - 3) << 12) | (i - found - 1)))
                    i += n
                    break
            else:
                blob.append(art[i])
                i += 1
    return blob


def gps():
    with TemporaryDirectory() as folder:
        obj = Path(folder) / "gps.o"
        out = obj.with_suffix(".bin")
        subprocess.run(["arm-none-eabi-as", HERE / "gps.s", "-o", obj], check=True)
        subprocess.run(
            ["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", obj, out],
            check=True,
        )
        return out.read_bytes()


def patch(source, edition, edits=None):
    if not __debug__ or sha(source) != PARENT[edition]["rom_sha256"]:
        raise ValueError("Use o par do guia de insígnias")
    result = bytearray(source)
    ranges = []

    def setat(pos, old, data):
        end = pos + len(data)
        if (
            len(old) != len(data)
            or source[pos:end] != old
            or any(a < end and pos < b for a, b in ranges)
        ):
            raise ValueError(hex(pos))
        ranges.append((pos, end))
        result[pos:end] = data

    def ref(pos, old, new):
        setat(pos, address(old), address(new))

    # A foz deslocou a tabela de layouts, liberando a cópia antiga.
    size = 1833 * 4
    assert pointer(source, 0x9B5EC) == 0x9E8B00 and address(DATA) not in source
    assert source[DATA : DATA + size] == source[0x9E8B00 : 0x9E8B00 + size]
    w, h = F["W"], F["H"]
    assert w * h * 2 <= size
    at = 0x4E652C

    def add(data):
        nonlocal at
        pos = at
        at += (len(data) + 3) & ~3
        assert at <= 0x4E6C00, hex(at)
        setat(pos, bytes(len(data)), data)
        return pos

    def links(rows):
        refpos = add(b"".join(pack("<IiBBxx", *row) for row in rows))
        return add(pack("<I", len(rows)) + address(refpos))

    def text(msg):
        punct = {" ": 0, "!": 0xAB, "?": 0xAC, ".": 0xAD, "\n": 0xFE}

        def code(c):
            if c in punct:
                return punct[c]
            if "A" <= c <= "Z":
                return ord(c) - 65 + 0xBB
            if "a" <= c <= "z":
                return ord(c) - 97 + 0xD5
            raise ValueError(c)

        return add(bytes(map(code, msg)) + b"\xff")

    cel, verm, foz, sea = [
        map_header(source, i) for i in (0x2506, 0x2505, 0x6008, 0x2525)
    ]
    for head, new in [(cel, (1, 32, 96, 9)), (verm, (3, -40, 96, 9))]:
        old = pointer(source, head + 12)
        count = unpack_from("<I", source, old)[0]
        begin = pointer(source, old + 4)
        rows = [unpack_from("<IiBB", source, begin + 12 * i) for i in range(count)]
        assert not any(row[0] == new[0] for row in rows)
        ref(head + 12, old, links(rows + [new]))
    l = pointer(source, verm)
    p, s = pointer(source, l + 16), pointer(source, l + 20)

    def read(tile, idx=12, fmt="8H", stride=16):
        base = pointer(source, (p if tile < 640 else s) + idx)
        return unpack_from(
            "<" + fmt, source, base + stride * (tile if tile < 640 else tile - 640)
        )

    # Subtiles do farol e da fachada. Agrupar os
    # usados e manter todas as animações do primário original de Kanto.
    sys.path.insert(0, str(ROOT / "tools/porymap"))
    from mapa import unpack_tiles

    lavender = pointer(source, pointer(source, map_header(source, 0x4C11)) + 20)
    custom = F["custom"](read)
    attrs = [0, 0] + [read(i, 16, "I", 4)[0] for i in F["LAMPS"]]
    for n in F["CABIN"]:
        local = n - 640
        block = list(
            unpack_from("<8H", source, pointer(source, lavender + 12) + 16 * local)
        )
        custom.append(block)
        attrs.append(
            unpack_from("<I", source, pointer(source, lavender + 16) + 4 * local)[0]
        )
    assert len(custom) == len(attrs)
    tiles = {}
    art = bytearray()
    for bank, low, high in [(s, 2, 8), (lavender, 8, len(custom))]:
        original = unpack_tiles(source, pointer(source, bank + 4))
        for i in range(low, high):
            block = list(custom[i])
            for j, word in enumerate(block):
                k = (word & 1023) - 640
                if k < 0:
                    continue
                if (bank, k) not in tiles:
                    tiles[bank, k] = 640 + len(art) // 32
                    art.extend(original[k * 32 : k * 32 + 32])
                block[j] = (word & ~1023) | tiles[bank, k]
            custom[i] = block
    palette = F["vessel"](source, read, art, custom, attrs)
    packed = lz77(art)
    assert 0x4E5E68 + len(packed) <= 0x4E6500
    setat(0x4E5E68, bytes(len(packed)), packed)
    assert unpack_tiles(result, 0x4E5E68) == art
    blocks = b"".join(pack("<8H", *t) for t in custom)
    data = blocks + pack("<%dI" % len(attrs), *attrs)
    # Após o fim da grade 96.8, a tabela antiga de GPS é uma cópia inativa.
    assert 0x9E8160 + len(data) <= 0x9E8700
    old = 0x4E24C8 + 0x9E8160 - 0x9E6FE8
    setat(0x9E8160, source[old : old + len(data)], data)
    # Reservar as paletas do canal na mesma tabela desativada do Atlas.
    pal_at = 0x9E8440
    pal_src = pointer(source, lavender + 8)
    colors = bytearray(source[pal_src : pal_src + 16 * 32])
    colors[8 * 32 : 9 * 32] = palette
    assert 0x9E8160 + len(data) <= pal_at and pal_at + len(colors) <= 0x9E8700
    base = old + pal_at - 0x9E8160
    setat(pal_at, source[base : base + len(colors)], colors)
    sec = add(
        source[lavender : lavender + 4]
        + address(0x4E5E68)
        + address(pal_at)
        + address(0x9E8160)
        + address(0x9E8160 + len(blocks))
        + source[lavender + 20 : lavender + 24]
    )
    border = add(pack("<4H", *([0x152B] * 4)))
    layout = add(
        pack("<II", w, h)
        + address(border)
        + address(DATA)
        + source[l + 16 : l + 20]
        + address(sec)
        + source[l + 24 : l + 28]
    )
    # Mesmo comando de batalha e mesmo encerramento dos nadadores do Atlas.
    events = []
    lines = [
        (
            "Primeira vez no cais?\nMostre seu SURF!",
            "Depois das ilhas siga\npara leste.",
        ),
        ("Uma corrida na areia?\nVamos batalhar antes!", "Vou descansar na praia."),
        ("Treino onde a corrente\nvira para leste!", "VERMILION fica a leste."),
        ("Consegue ver as luzes\ndo porto?", "Siga ao norte para\nchegar a CELADON."),
    ]
    for i, ((x, y, move, sight, trainer, gfx), (intro, after)) in enumerate(
        zip(F["TRAINERS"], lines, strict=True), 1
    ):
        code = bytearray(source[0x3F5D41 : 0x3F5D41 + 50])
        assert code[:3] == b"\x5c\x04\x00" and code[-3:] == b"\x09\x02\x02"
        code[3:5] = pack("<H", trainer)
        code[5:9] = address(text(intro))
        code[43:47] = address(text(after))
        events.append(
            pack(
                "<BHBhhBBBxHHIHxx",
                i,
                gfx,
                0,
                x,
                y,
                1,
                move,
                0,
                1,
                sight,
                0x8000000 + add(code),
                0,
            )
        )
    sign_text = text("PORTO DE CELADON\nSul e leste para VERMILION.")
    script = add(b"\x0f\x00" + address(sign_text) + b"\x09\x03\x02")
    sign = add(pack("<hhBBxxI", 18, 2, 0, 0, 0x8000000 + script))
    gate = add(pack("<hhBBBB", 22, 14, 0, 0, 10, 96))
    obj = add(
        bytes([len(events), 1, 0, 1])
        + address(add(b"".join(events)))
        + address(gate)
        + bytes(4)
        + address(sign)
    )
    # A mesma sala dos portos do jogo. Eventos próprios deixam as duas
    # saídas no tablado de Celadon sem alterar nenhum destino de Pallet.
    harbor = map_header(source, 0x4C29)
    staff = pointer(source, pointer(source, harbor + 4) + 4)
    network = run_path(str(HERE / "balsa.py"))
    captain = network["install"](source, setat, add, text)
    # Copiar somente o barqueiro. O navio no interior de Pallet é outro objeto.
    sailor = bytearray(source[staff + 24 : staff + 48])
    assert sailor[1:3] == pack("<H", 49)
    sailor[16:20] = address(captain)
    exits = add(b"".join(pack("<hhBBBB", x, 14, 0, 0, 9, 96) for x in (11, 12)))
    inside = add(bytes([1, 2, 0, 0]) + address(add(sailor)) + address(exits) + bytes(8))
    room = add(
        source[harbor : harbor + 4]
        + address(inside)
        + source[harbor + 8 : harbor + 20]
        + bytes([94])
        + source[harbor + 21 : harbor + 28]
    )
    head = add(
        address(layout)
        + address(obj)
        + source[foz + 8 : foz + 12]
        + address(links([(2, -32, 37, 6), (4, 40, 37, 5)]))
        + source[sea + 16 : sea + 18]
        + pack("<H", 1836)
        + bytes([94, 0, 2, 3, 0, 0, 5, 0])
    )
    old = 0x9E87CC
    setat(0x4E6500, bytes(44), source[old : old + 36] + address(head) + address(room))
    ref(0x1516C90 + 96 * 4, old, 0x4E6500)
    # O GPS da v13 já foi transferido. Preservar 1835 layouts e usar o próximo ID.
    setat(0x9EA7AC, source[0x4E5C8C:0x4E5C90], address(layout))
    owner = pointer(source, 0x89F928)
    ref(0x89F928, owner, add(source[owner : owner + 18] + pack("<HH", 94, 94)))
    setat(0x89F92C, pack("<I", 9), pack("<I", 11))
    # Mover o pequeno leitor de versão (Thumb independente da posição) após o novo ponto.
    end = 0x4E24C8 + 1221 * 12
    assert end == 0x4E5E04

    setat(0x188D34, call(end, 0x188D34), call(0x4E5E1C, 0x188D34))
    setat(
        end,
        source[end : end + 96],
        pack("<HHBBxxI", 0x6009, 94, 65, 39, 0x8000000 + text("CANAL CELADON"))
        + pack("<HHBBxxI", 0x600A, 94, 65, 29, 0x8000000 + text("PORTO DE CELADON"))
        + source[end : end + 72],
    )
    for pos in (0x17AA24, 0x17AEEC, 0x17AF60):
        setat(pos, pack("<I", 1221), pack("<I", 1223))
    for pos, site, prev, code, limit in [
        (0x4E6C00, 0x151292, 0x4F3900, H["compile_hook"](), 768),
        (0x4E6F00, 0x17AF96, 0x4F3B00, gps(), 256),
    ]:
        assert 0 < len(code) <= limit
        setat(pos, bytes(len(code)), code)
        setat(site, call(prev, site), call(pos, site))
    ink(source, setat)
    # O mapa inicial para o editor é mar vazio com uma amostra do fim do banco.
    start = pack("<H", 640 + len(attrs) - 1) + pack("<H", F["SEA"]) * (w * h - 1)
    for lid, off, seed, width in (
        (487, 0x137DABC, None, 60),
        (486, 0x137CB98, None, 48),
        (1836, DATA, start, w),
    ):
        grid = bytearray(seed or source[off : off + width * 40 * 2])
        if edits:
            for x, y, old, new in edits[str(lid)]:
                pos = (x + width * y) * 2
                assert 0 <= x < width and unpack_from("<H", grid, pos)[0] == old
                grid[pos : pos + 2] = pack("<H", new)
        setat(off, source[off : off + len(grid)], grid)
    return bytes(result), ranges


def ink(source, setat):
    from collections import defaultdict

    cells = unpack_from("<1024H", source, 0x9EA918)
    pens = defaultdict(int)
    for x, y in (
        [(64, 29)] + [(65, y) for y in range(29, 40)] + [(x, 39) for x in range(66, 74)]
    ):
        slot = cells[(y // 8 + 3) * 32 + x // 8 + 1] & 1023
        assert sum((c & 1023) == slot for c in cells) == 1
        pos = 0x915CB8 + slot * 32 + (y % 8) * 4 + x % 8 // 2
        shift = 4 * (x % 2)
        pens[pos] = ((pens[pos] or source[pos]) & ~(15 << shift)) | (2 << shift)
        for base in (0x9098B4, 0x9DABE8):
            for row in (2 * y, 2 * y + 1):
                pens[base + 224 * row + x] = 0x22
    for pos, value in sorted(pens.items()):
        setat(pos, source[pos : pos + 1], bytes([value]))


def atlas(rom):
    from PIL import Image

    cells = unpack_from("<1024H", rom, 0x9EA918)
    palette = [
        tuple(((word >> k) & 31) * 255 // 31 for k in (0, 5, 10))
        for word in unpack_from("<16H", rom, 0x9187F8)
    ]
    im = Image.new("RGB", (224, 112))
    for y in range(112):
        for x in range(224):
            t = cells[(y // 8 + 3) * 32 + x // 8 + 1]
            dx = x % 8 ^ (7 if t & 1024 else 0)
            dy = y % 8 ^ (7 if t & 2048 else 0)
            v = rom[0x915CB8 + 32 * (t & 1023) + 4 * dy + dx // 2] >> (dx % 2 * 4)
            im.putpixel((x, y), palette[v & 15])
    return im.resize((1120, 560), 0)


def checked(source, ed, reverse):
    row = json.loads((HERE / "manifest.json").read_bytes())[ed]
    before, after = (
        ("rom_sha256", "parent_sha256") if reverse else ("parent_sha256", "rom_sha256")
    )
    name = ed + ("-volta" if reverse else "")
    code = (HERE / (name + ".bps")).read_bytes()
    if sha(source) != row[before] or sha(code) != row[name + "_sha256"]:
        raise ValueError("Base ou patch incorreto")
    out = apply(code, source)
    if sha(out) != row[after] or len(out) != len(source):
        raise ValueError("Montagem divergente")
    return out


def install(source, ed):
    return checked(source, ed, False)


def parent(source, ed):
    return checked(source, ed, True)


def build(base, out):
    out.mkdir(exist_ok=True, parents=True)
    from editor import edit

    edits = edit(base, out, patch, F)
    manifest = {}
    for ed in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        source = (base / name).read_bytes()
        target, spans = patch(source, ed, edits)
        atlas(target).save(out / "mapa.png")
        entry = {"parent_sha256": sha(source), "rom_sha256": sha(target)}
        for a, b, k in [(source, target, ed), (target, source, ed + "-volta")]:
            delta = bps(a, b)
            assert apply(delta, a) == b
            entry[k + "_sha256"] = sha(delta)
            (out / (k + ".bps")).write_bytes(delta)
        entry["writes"] = [[hex(x), hex(y)] for x, y in sorted(spans)]
        manifest[ed] = entry
        (out / name).write_bytes(target)
        print(ed, sha(target), flush=True)
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("out", type=Path)
    opts = parser.parse_args()
    if not __debug__ or opts.base.resolve() == opts.out.resolve():
        raise ValueError("Use pastas diferentes e Python sem -O")
    build(opts.base, opts.out)
