"""Curvas de grama baixa na areia, preservando a espuma em cada quadrante."""

from collections import defaultdict
from struct import pack_into, unpack_from, iter_unpack
from pathlib import Path
from runpy import run_path

from mapa import pointer, terrain
from terreno import CORNERS, DIRS, GRASS, adjacent, grid, FRINGE

verge = run_path(
    str(Path(__file__).resolve().parent.parent / "gen1-4-praias-ilhotas/montar.py")
)["verge"]


def hoenn(i, h, v, diag, original):
    flip = 0x400 * i
    if h and v:
        return 0x50FB ^ flip
    if h:
        return 0x510B ^ (flip & 0x400)
    if v:
        return 0x50FC ^ (flip & 0x800)
    if diag:
        return 0x592A ^ flip
    return original


def trim(game, k, cells, patch):
    lid = game.lids[k]
    fr = game.limits[lid][0] == 640
    for (x, y), raw in sorted(cells.items()):
        if raw >> 12 != 3 or raw == GRASS:
            continue
        mid = raw & 1023
        bank = game.resources[game.banks[lid, int(mid >= 512)][9:]]
        words = list(unpack_from("<8H", bank[1], (mid % 512) * 16))
        attr = unpack_from("<I", bank[2], (mid % 512) * 4)[0]
        changed = False
        for i, (dx, dy) in enumerate(CORNERS):
            near = [p in patch for p in ((x + dx, y), (x, y + dy), (x + dx, y + dy))]
            if not any(near):
                continue
            if fr and words[i] in (0x5020, 0x5021):
                words[i] = verge(i, *near, words[i])
                changed = True
            elif not fr and words[i] in (0x5108, 0x5118) and words[i] == words[4 + i]:
                words[i] = words[4 + i] = hoenn(i, *near, words[i])
                changed = True
        if changed:
            yield (x, y), (tuple(words), attr)


def patches():
    from csv import DictReader

    path = Path(__file__).resolve().parent.parent / "gen1-4-ilhotas-surf/ilhas.tsv"
    areas = defaultdict(set)
    with path.open() as f:
        for row in DictReader(f, delimiter="\t"):
            k = tuple(map(int, row["mapa"].split(".")))
            areas[k].update(
                tuple(map(int, s.split(","))) for s in row["coordenadas"].split()
            )
    return areas


def prepare(game, out):
    data = game.data
    used = defaultdict(set)
    for l in game.layouts.values():
        w, h, a, border, fr, *_ = terrain(data, l)
        att = pointer(data, pointer(data, l + 20) + 16)
        used[att].update(v & 1023 for (v,) in iter_unpack("<H", a + border))
    variants, copies, entries = defaultdict(dict), {}, {}
    for k, patch in patches().items():
        lid = game.lids[k]
        l = game.layouts[lid]
        orig = grid(game, k)
        if not all(orig[p] == GRASS for p in patch):
            raise ValueError(k)
        cells = orig.copy()
        for p in patch:
            for n in adjacent(p, DIRS + CORNERS):
                if orig[n] in FRINGE.values():
                    cells[n] = 0x3115
        s = pointer(data, l + 20)
        q, att = pointer(data, s + 12), pointer(data, s + 16)
        cut, _, sec = game.limits[lid]
        stride = 4 if cut == 640 else 2
        # Mossdeep e o canal não têm blocos vazios em quantidade suficiente.
        # Copiar só os metatiles e atributos. Arte e animação ficam vinculadas.
        clone = {0x1141808: (0x12AD400, 504), 0x9E8160: (0x1331D00, 96)}.get(q)
        if clone:
            base, capacity = clone
            b = base + 24
            a = b + 16 * capacity
            if base not in copies:
                if any(out[base : a + stride * capacity]) or sec > capacity:
                    raise ValueError(hex(base))
                copies[base] = s
                out[base:b] = data[s : s + 24]
                out[b : b + 16 * sec] = data[q : q + 16 * sec]
                out[a : a + stride * sec] = data[att : att + stride * sec]
                pack_into("<II", out, base + 12, 0x8000000 + b, 0x8000000 + a)
                used[a] = used[att].copy()
            if copies[base] != s:
                # A variante costeira conserva seus próprios gráficos e paletas.
                if base != 0x12AD400 or {copies[base], s} != {0x10B8F60, 0x1FE64FC}:
                    raise ValueError(hex(s))
                base -= 24
                if any(data[base : base + 24]):
                    raise ValueError(hex(base))
                out[base : base + 24] = data[s : s + 24]
                pack_into("<II", out, base + 12, 0x8000000 + b, 0x8000000 + a)
            pack_into("<I", out, l + 20, 0x8000000 + base)
            q, att, sec = b, a, capacity
        bank = variants[q]
        for p, token in trim(game, k, cells, patch):
            if token not in bank:
                for i in range(sec):
                    block, attr = q + 16 * i, att + stride * i
                    if cut + i in used[att]:
                        continue
                    if not clone and (
                        any(out[block : block + 16]) or any(out[attr : attr + stride])
                    ):
                        continue
                    words, value = token
                    pack_into("<8H", out, block, *words)
                    if stride == 4:
                        pack_into("<I", out, attr, value)
                    else:
                        pack_into("<H", out, attr, (value & 255) | (value >> 29) << 12)
                    used[att].add(cut + i)
                    bank[token] = cut + i
                    break
                else:
                    raise ValueError(f"Banco cheio em {k}")
            cells[p] = (cells[p] & 0xFC00) | bank[token]
        rows = [
            (x, y, v, cells[x, y]) for (x, y), v in orig.items() if cells[x, y] != v
        ]
        if rows:
            entries[k] = rows
    return entries
