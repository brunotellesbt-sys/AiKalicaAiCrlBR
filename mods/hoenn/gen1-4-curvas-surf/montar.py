"""Fundos diagonais. A leitura do #360 só consulta o que a grade e os vizinhos não desenharam."""

import json
import sys
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from struct import iter_unpack, pack, pack_into, unpack_from

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
base = run_path(str(HERE.parent / "gen1-4-coast04/camera.py"))
DIR = base["DIRECTORY"]
Campaign = base["Campaign"]
rectangles = run_path(str(HERE.parent / "gen1-4-orla14/montar.py"))["rectangles"]
transform = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))["transform"]


def install(data, edition):
    return transform(data, edition, False, HERE)


def parent(data, edition):
    return transform(data, edition, True, HERE)


def views(g):
    def grid(key):
        desc, raw, *_ = g.layout(g.lids[key])
        return [
            [t & 1023 for t in row] for row in iter_unpack(f"<{desc['width']}H", raw)
        ]

    def copy(a, dx, dy, cols, rows):
        return {
            (x - dx, y - dy): a[y][x] for x in cols for y in rows if a[y][x] != 0x170
        }

    def put(points, x, y, blocks):
        for j, t in enumerate(blocks):
            points[x + j, y] = t

    # Na Sea412, o fim de J9 reaparece na saída sul para Sea417.
    # O norte já foi montado na camada anterior, até y=1.
    city = grid((0, 8))
    south = copy(city, 40, 61, range(33, 40), range(66, 72))
    put(south, -7, 2, city[71][32:34])
    put(south, -7, 3, [0x173] * 3 + [0x174])
    put(south, -7, 4, [0x071] * 3 + [0x0BE, 0x173, 0x174])
    yield (94, 12), south

    # Na ponta de Mossdeep há dois planos. A cidade segue para a Rota 127,
    # enquanto o canal segue para Sea331. Nunca pintar pedra na água da 331.
    coast = grid((0, 6))
    cap = [0x17D, 0x079, 0x079, 0x079, 0x17E]
    assert coast[39][73:78] == cap
    for key, dx, dy in [((93, 31), 57, 40), ((93, 32), 79, 40), ((95, 87), 79, 41)]:
        points = copy(coast, dx, dy, range(73, 78), range(35, 39))
        put(points, 73 - dx, 39 - dy, cap)
        yield key, points
    # As duas saídas 09 e 10 ficam separadas por quatro fileiras no Atlas.
    # Unir as pontas da encosta sem cobrir a linha de recifes em x=0.
    for key, dy in [((93, 12), 0), ((93, 13), 1)]:
        points = copy(coast, 79, 10 + dy, range(72, 79), range(8, 11))
        put(points, -7, 1 - dy, [0x075] * 3 + [0x17C])
        put(points, -7, 2 - dy, [0x075] * 3 + [0x17C])
        points.update(copy(coast, 79, 25 + dy, range(72, 79), range(28, 33)))
        if dy:
            points.update(copy(coast, 79, 26, range(73, 78), range(35, 37)))
        yield key, points

    # Rota 132 vista ao norte da Sea448. Projetar as pedras nos dois lados
    # da emenda. Os rochedos pertencem ao banco primário comum.
    rocks = grid((0, 47))
    for key, dx, cols in [((94, 47), 1, range(40)), ((94, 48), 33, range(26, 33))]:
        pts = copy(rocks, dx, 40, cols, range(35, 40))
        yield (
            key,
            {
                q: t
                for q, t in pts.items()
                if t in {0x175, 0x176, 0x17D, 0x17E, 0x150, 0x151, 0x158, 0x159, 0x1F9}
            },
        )


def project(data):
    g = Campaign(data)
    raw = bytearray(data)
    sources = list(views(g))
    entries = {}
    refs = []
    for i in range(46):
        ptr, off, length = unpack_from("<IHH", data, DIR + 8 * i)
        assert ptr and ptr not in entries and not length % 6
        entries[ptr] = DIR + 8 * i
        refs.extend(range(DIR + off + 4, DIR + off + length, 6))
    start = DIR + 8 * 46
    assert data[start : start + 4] == bytes(4)
    extra = len(sources) - 1
    art = start + 4
    moved = extra * 8
    assert art + moved <= DIR + 0x224
    target = 0x46F730
    assert target + moved < 0x46F800 and not any(data[target : target + moved])
    raw[target : target + moved] = data[art : art + moved]
    for r in refs:
        old = unpack_from("<H", data, r)[0]
        if art <= DIR + old < art + moved:
            pack_into("<H", raw, r, old + target - art)
    # Espaços livres entre as rotinas já instaladas.
    spans = iter([(0x47B520, 0x47B900), (0x4791C0, 0x479400), (0x47A780, 0x47AA00)])
    cur, end = next(spans)
    for key, points in sources:
        lid = g.lids[key]
        assert [k for k, l in g.lids.items() if l == lid] == [key]
        desc = g.layout(lid)[0]
        assert desc["primary_tileset"] == "gTileset_P10B9050"
        w, h = desc["width"], desc["height"]
        assert all(
            -7 <= x < w + 8 and -7 <= y < h + 8 and not (0 <= x < w and 0 <= y < h)
            for x, y in points
        ), (key, w, h)
        buf = b"".join(
            pack("<4BH", x + 7, u + 7, y + 7, v + 7, t | 0x8000)
            for x, u, y, v, t in rectangles(points)
        )
        ptr = g.layouts[lid] + 0x08000000
        if key == (94, 12):
            slot = entries[ptr]
            off, n = unpack_from("<HH", data, slot + 4)
            buf = data[DIR + off : DIR + off + n] + buf
        else:
            assert ptr not in entries
            slot = start
            start += 8
        if cur + len(buf) > end:
            cur, end = next(spans)
        assert cur + len(buf) <= end and not any(data[cur : cur + len(buf)])
        raw[cur : cur + len(buf)] = buf
        pack_into("<IHH", raw, slot, ptr, cur - DIR, len(buf))
        cur += len(buf)
    assert start == art + moved - 4
    pack_into("<I", raw, start, 0)
    return bytes(raw)


def build(roms, migration, out):
    out.mkdir(exist_ok=True, parents=True)
    bps = run_path(str(ROOT / "tools/rom_hacks/remove_hm_walls.py"))["bps"]
    apply = run_path(str(ROOT / "tools/unova/bps.py"))["apply"]
    source = json.loads((migration / "montagem/manifest.json").read_bytes())
    log = {"arquivos": source["arquivos"]}
    assert sorted(log["arquivos"]) == sorted(
        [f"data/layouts/J{i}/map.bin" for i in (7, 9, 43, 1525)]
    )
    for ed in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        a = (roms / name).read_bytes()
        assert sha256(a).hexdigest() == source[ed]["parent_sha256"]
        terrain = (migration / "roms" / name).read_bytes()
        assert sha256(terrain).hexdigest() == source[ed]["rom_sha256"]
        b = project(base["project"](terrain))
        meta = log[ed] = {
            "parent_sha256": sha256(a).hexdigest(),
            "rom_sha256": sha256(b).hexdigest(),
            "porymap_sha256": source[ed]["rom_sha256"],
        }
        (out / name).write_bytes(b)
        for suffix, x, y in [("", a, b), ("-volta", b, a)]:
            patch = bps(x, y)
            assert apply(patch, x) == y
            meta[ed + suffix + "_sha256"] = sha256(patch).hexdigest()
            (out / (ed + suffix + ".bps")).write_bytes(patch)
        print(ed, meta["rom_sha256"])
    (out / "manifest.json").write_text(json.dumps(log, indent=2) + "\n")


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
