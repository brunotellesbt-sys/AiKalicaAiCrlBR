"""Completar ângulos ainda sem captura nas bordas do Atlas, sem repetir os já cobertos."""

from collections import defaultdict

from campo import DIR, WATER, lines


def extra(atlas):
    covered = defaultdict(set)
    for suite in (atlas.tests, atlas.landings, atlas.walls):
        for tag, steps in suite():
            for n, x, y, *_ in steps:
                covered[n].add((x, y))
    # Percurso completo da 091 e quina corrigida em ever.py.
    covered["Sea091"].update((x, 0) for x in range(24))
    covered["Sea412"].update((x, 0) for x in range(1, 7))
    names = sorted(
        {a for a, *_ in lines if a.startswith(("Sea", "Scene"))},
        key=lambda n: (n[:3], -int(n[-3:])),
    )
    for n in names:
        a = atlas.grid(n)
        h, w = len(a), len(a[0])
        water = {
            (x, y) for y, row in enumerate(a) for x, t in enumerate(row) if t in WATER
        }
        rim = {
            (x, y)
            for y, row in enumerate(a)
            for x, t in enumerate(row)
            if x in (0, w - 1)
            or y in (0, h - 1)
            or (
                t not in WATER
                and (
                    t & 0xC00
                    or any((x + dx, y + dy) in water for _, dx, dy in DIR.values())
                )
            )
        }

        def frame(x, y):
            return {
                (i, j)
                for i in range(x - 7, x + 8)
                for j in range(y - 4, y + 5)
                if abs(i - x) > 1 or abs(j - y) > 1
            }

        for pt in covered[n]:
            rim.difference_update(frame(*pt))
        if not rim:
            continue
        # Para o segundo lote de mar aberto, evitar acionar o campo de
        # visão de um nadador ao posicionar a câmera (Sea488 e seguintes).
        if n.startswith("Sea") and n <= "Sea488":
            for obj in atlas.g.map(atlas.ids[n])["object_events"]:
                for _, dx, dy in DIR.values():
                    for i in range(4):
                        water.discard((obj["x"] + i * dx, obj["y"] + i * dy))
        candidates = {pt: frame(*pt) & rim for pt in sorted(water)}
        while rim and candidates:
            best = max(candidates, key=lambda pt: len(candidates[pt] & rim))
            cells = candidates.pop(best) & rim
            if not cells:
                break
            rim -= cells
            x, y = best
            yield f"{n}-{x}-{y}", [(n, x, y, "inicio")]
        # Uma borda de até três casas pode ficar sob o sprite em todas as posições locais.
        if rim:
            assert n in SMALL


SMALL = {
    "Sea367": ("Sea345", 0, 4),
    "Sea332": ("Sea334", 0, 1),
    "Sea301": ("Sea304", 1, 1),
    "Sea254": ("Sea257", 15, 1),
    "Sea250": ("Sea251", 1, 1),
    "Sea176": ("Sea163", 22, 4),
    "Sea143": ("Sea150", 30, 1),
}


def small():
    for n, (b, x, y) in SMALL.items():
        yield n, [(b, x, y, "inicio")]
