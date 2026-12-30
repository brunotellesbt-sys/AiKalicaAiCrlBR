"""Conferir a grade no projeto e nas duas ROMs, ler os tiles nativos e localizar praias."""

import json
import sys
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from campo import DIR, ROOT, WATER, Atlas, lines
from padroes import check
from PIL import Image
from revisar_tiles import read_map


def beaches(grid):
    """Componentes de terra e, para cada um, uma entrada a partir da água."""
    land = {
        (x, y)
        for y, row in enumerate(grid)
        for x, t in enumerate(row)
        if t >> 12 == 3 and not t & 0xC00
    }
    while land:
        todo = [min(land, key=lambda p: p[::-1])]
        land.remove(todo[0])
        launches = []
        for x, y in todo:
            for d, (_, dx, dy) in DIR.items():
                u, v = x - dx, y - dy
                if (u, v) in land:
                    land.remove((u, v))
                    todo.append((u, v))
                elif (
                    0 <= v < len(grid) and 0 <= u < len(grid[0]) and grid[v][u] in WATER
                ):
                    launches.append((u, v, d, x, y))
        if launches:
            yield max(
                launches,
                key=lambda a: sum(
                    abs(x - a[0]) <= 6 and abs(y - a[1]) <= 4 for x, y in todo
                ),
            )


def inspect(out):
    atlases = [
        Atlas(ROOT / f"roms/Pokemon-Journey-Gen1-4-{ed}.gba")
        for ed in ("Normal", "Hard")
    ]
    games = [a.g for a in atlases]
    names = sorted(
        {n for n, *_ in lines if n.startswith(("Scene", "Sea"))}, reverse=True
    )
    assert len(names) == 471
    with (
        ZipFile(ROOT / "Porymap/Journey-Gen1-4.zip") as project,
        ZipFile(out / "Plantas.zip", "w", ZIP_DEFLATED) as z,
    ):
        layouts = {
            r["id"]: r
            for r in json.loads(project.read("data/layouts/layouts.json"))["layouts"]
        }
        for name in names:
            k = atlases[0].ids[name]
            assert atlases[1].ids[name] == k
            grid, art, info, _, _ = read_map(games, k, None)
            m = games[0].map(k)
            src = json.loads(project.read(f"data/maps/JourneyAtlas{name}/map.json"))
            assert (
                m["connections"] == src["connections"] == games[1].map(k)["connections"]
            )
            layout = layouts[src["layout"]]
            assert (layout["width"], layout["height"]) == (grid.width, grid.height)
            assert (
                project.read(layout["blockdata_filepath"])
                == games[0].layout(games[0].lids[k])[1]
            )
            warnings, _ = check(grid, (0, 0, grid.width - 1, grid.height - 1), art)
            imgs = {t: art.image(t & 1023) for t in set(grid.cells)}
            im = Image.new("RGB", (16 * grid.width, 16 * grid.height))
            for j, t in enumerate(grid.cells):
                im.paste(imgs[t], ((j % grid.width) * 16, (j // grid.width) * 16))
            buf = BytesIO()
            im.save(buf, "PNG")
            z.writestr(name + ".png", buf.getvalue())
            exits = (
                list(beaches(atlases[0].grid(name))) if name.startswith("Scene") else []
            )
            print(
                name,
                info["mapa"],
                grid.width,
                grid.height,
                len(exits),
                json.dumps({t: sorted(w) for t, w in warnings.items()}),
                sep="\t",
                flush=True,
            )


if __name__ == "__main__":
    inspect(Path(sys.argv[1]))
