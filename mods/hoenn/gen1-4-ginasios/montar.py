"""Repaginação dos oito ginásios extras sobre as ROMs do #344."""

from pathlib import Path
import json, sys
from hashlib import sha256
from struct import pack, pack_into, unpack_from
from runpy import run_path
from shutil import copytree
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [
    str(HERE),
    str(HERE.parent / "gen1-4-plantas"),
    str(ROOT / "tools/porymap"),
    str(ROOT / "tools/hoenn"),
]
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def migrate(buf):
    from montar_plantas import ENTRY, room, BASE
    from percursos import SPECS

    # O migrador anterior usa a coordenada do guia para reconhecer saves antigos.
    # Só o discriminador e o deslocamento de restauração mudam de +4 para +2.
    code = bytes.fromhex((BASE.parent / "gen1-4-plantas/continue.hex").read_text())
    assert buf[ENTRY : ENTRY + len(code)] == code
    for old, new in ((b"\x04\x30", b"\x02\x30"), (b"\x04\x38", b"\x02\x38")):
        assert code.count(old) == 1
        pos = ENTRY + code.index(old)
        buf[pos : pos + 2] = new
    for i, (_, w, h, *_) in enumerate(SPECS):
        pos = ENTRY + len(code) + i * 8
        src, gx, c, y, _ = unpack_from("<IBBBB", buf, pos)
        assert (src, gx, c, y) == (
            room(buf, i)[1] + 0x8000000,
            w // 2 + 4,
            w // 2,
            h - 3,
        )
        buf[pos + 4] = c + 2


def art(buf, game, i):
    from montar_plantas import room, pointer
    from percursos import SPECS, geometry, leader
    from cenarios import palette, terrain, ground

    name, w, h, *_ = SPECS[i]
    k = 87, i
    lid = game.lids[k]
    grid, actors, bank = room(buf, i)
    assert (
        lid == 920 + i
        and sum(pointer(buf, layout + 20) == bank for layout in game.layouts.values())
        == 1
    )
    area, trail, students = geometry(i)
    assert unpack_from("<hh", buf, actors + 4) == leader(i)
    pack_into("<h", buf, actors + 28, w // 2 + 2)
    for j, (x, y, f) in enumerate(students):
        ev = actors + (2 + j) * 24
        assert buf[ev + 12] == 1 and buf[ev + 14] == 6
        pack_into("<hh", buf, ev + 4, x, y)
        buf[ev + 9] = f
    tex, meta, _, _ = game.resources[game.banks[lid, 1][9:]]
    n = len(meta) // 16
    original = pointer(buf, bank + 16)
    flags = bytearray(buf[original : original + 2 * n])
    assert flags[-6:] == bytes.fromhex("650065000000")
    oldcolors = pointer(buf, bank + 8)
    colors = bytearray(buf[oldcolors : oldcolors + 512])
    for q, rgb in enumerate(palette(i)):
        value = sum(
            ((rgb >> shift) & 255) // 8 << (5 * b) for b, shift in enumerate((16, 8, 0))
        )
        pack_into("<H", colors, 32 * 7 + q * 2, value)
    tiles = [tex[j : j + 32] for j in range(0, 32 * 52, 32)]
    indices = {}
    blank = len(tiles)
    tiles.append(bytes(32))

    def block(image):
        words = []
        for y in (0, 8):
            for x in (0, 8):
                p = image.crop((x, y, x + 8, y + 8)).tobytes()
                raw = bytes((a or 1) + (b or 1) * 16 for a, b in zip(p[::2], p[1::2]))
                if raw not in indices:
                    indices[raw] = len(tiles)
                    tiles.append(raw)
                words.append(0x7200 + indices[raw])
        return pack("<8H", *words, *([0x200 + blank] * 4))

    surface = terrain(i)
    deck = bytearray(meta[:-16] + block(ground(i, 0)))
    ids = {}
    words = []
    for y in range(h):
        for x in range(w):
            p = x, y
            if y == h - 1 and p in area:
                b = unpack_from("<H", buf, grid + 2 * (y * w + x))[0]
                assert b & 511 in (n - 3, n - 2)
                words.append(b)
                continue
            stamp = block(surface[p])
            if stamp not in ids:
                ids[stamp] = len(deck) // 16
                deck += stamp
                flags += bytes(2)
            b = (0x3200 if p in area else 0x3600) + ids[stamp]
            words.append(b)
    print(name, len(tiles), "tiles", len(deck) // 16, "blocos", flush=True)
    assert len(tiles) <= 512 and len(deck) <= 0x1800 and len(flags) <= 0x400
    start = 0x122C000 + 0x6000 * i
    assert not any(buf[start : start + 0x6000])
    # Bancos exclusivos de 512 tiles de 4 bpp. Conservar a dupla de saída original.
    buf[bank] = 0
    for pos, offset, data in [
        (4, 0, b"".join(tiles)),
        (8, 0x4000, colors),
        (12, 0x4200, deck),
        (16, 0x5A00, flags),
    ]:
        addr = start + offset
        pack_into("<I", buf, bank + pos, 0x08000000 + addr)
        buf[addr : addr + len(data)] = data
    # A exportação mede o banco pela referência máxima. Reservá-la no canto
    # da grade de trabalho até o Porymap gravar o terreno definitivo.
    pack_into("<H", buf, grid, 0x3600 + max(ids.values()))
    rows = []
    for j, value in enumerate(words):
        old = unpack_from("<H", buf, grid + 2 * j)[0]
        if value != old:
            rows.append((j % w, j // w, old, value))
    return rows


def prepare(game):
    buf = bytearray(game.data)
    migrate(buf)
    rows = {i: art(buf, game, i) for i in range(8)}
    return bytes(buf), rows


def build(base, out):
    import migrar
    from aplicar_edicoes import patch

    raw = migrar.pair(base)
    hashes = json.loads(
        (HERE.parent / "gen1-4-circuit-inicio/manifest.json").read_bytes()
    )
    assert all(sha256(d).hexdigest() == hashes[e]["rom_sha256"] for e, d in raw.items())
    with TemporaryDirectory() as tmp:
        before, ref, editor, after = [
            Path(tmp) / n for n in ("base", "arte", "editor", "final")
        ]
        migrar.export(before, raw)
        migrar.check_archive(before, base / migrar.ARCHIVE.name)
        g, h = migrar.common(raw)
        normal, rows = prepare(g)
        hard, other = prepare(h)
        assert rows == other
        pair = {"Normal": normal, "Hard": hard}
        migrar.export(ref, pair)
        copytree(ref, editor)
        for i, edits in rows.items():
            common["edit"](editor, g.lids[87, i], g.names[87, i], edits)
        paths = migrar.differences(ref, editor)
        assert paths == {f"data/layouts/J{920+i}/map.bin" for i in range(8)}
        final = {ed: bytes(patch(data, editor, paths)) for ed, data in pair.items()}
        migrar.export(after, final)
        if diff := migrar.differences(after, editor):
            raise ValueError(sorted(diff)[:8])
        delta = migrar.differences(before, after)
        migrar.save_pair(out, raw, final, delta, after)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
