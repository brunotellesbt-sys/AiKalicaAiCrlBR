"""Inventário L2 de entradas, fachadas e acessos no arquivo completo do Porymap."""

from collections import deque
import json
from pathlib import Path
from struct import iter_unpack
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
L1 = ROOT / "mods/hoenn/gen1-4-moradias"
# Portas da L1 e mapa de conexão, que não é outra cidade.
ABERTAS = {2, 3, 4, 8, 484, 486, 487, 489, 609}
SERVICOS = ("VOLUNTEER_POKEMON_HOUSE",)
DIRECOES = ((1, 0, "L"), (-1, 0, "O"), (0, 1, "S"), (0, -1, "N"))


def caminho(grid, start, portas=()):
    """Distâncias mínimas entre calçadas na grade, sem atravessar as portas."""
    todo = deque([start])
    moves = {start: ""}
    while todo:
        x, y = todo.popleft()
        for dx, dy, key in DIRECOES:
            i, j = x + dx, y + dy
            if not 0 <= j < len(grid) or not 0 <= i < len(grid[j]) or (i, j) in moves:
                continue
            b = grid[j][i]
            if (
                (i, j) in portas
                or b & 0xC00
                or b >> 12 == 1
                or (grid[y][x] >> 12 and b >> 12 and grid[y][x] >> 12 != b >> 12)
            ):
                continue
            moves[i, j] = moves[x, y] + key
            todo.append((i, j))
    return moves


def houses(archive):
    with ZipFile(archive) as z:

        def read(path):
            return json.loads(z.read(path))

        maps = [read(n) for n in z.namelist() if n.endswith("/map.json")]
        layouts = {l["id"]: l for l in read("data/layouts/layouts.json")["layouts"]}
        grids = {}
        for m in maps:
            l = layouts[m["layout"]]
            if m["id"] == "MAP_FUCHSIA_CITY_HOUSE2":
                grids["fundos"] = [
                    row
                    for row in iter_unpack(
                        "<%dH" % l["width"], z.read(l["blockdata_filepath"])
                    )
                ]
            if m["map_type"] not in ("MAP_TYPE_1", "MAP_TYPE_2"):
                continue
            lid = int(l["id"][8:])
            if lid in ABERTAS | {491}:
                continue
            data = z.read(l["blockdata_filepath"])
            grids[lid] = [row for row in iter_unpack("<%dH" % l["width"], data)]
    return inspect(maps, grids)


def inspect(maps, grids):
    by_id = {m["id"]: m for m in maps}
    addresses = json.loads((L1 / "enderecos.json").read_bytes())
    people = {tuple(h["town"]): h for h in addresses}
    keys = {
        r.split("\t")[3]: tuple(map(int, r.split("\t")[:2]))
        for r in (ROOT / "tools/porymap/mapas.tsv").read_text().splitlines()[1:]
    }
    towns = {
        int(m["layout"][8:]): m
        for m in maps
        if m["map_type"] in ("MAP_TYPE_1", "MAP_TYPE_2")
        and int(m["layout"][8:]) in grids
    }
    assert len(towns) == 25

    def residential(id):
        return "HOUSE" in id and not id.endswith(SERVICOS)

    def floors(id):
        todo = [id]
        seen = set()
        while todo:
            current = todo.pop()
            if current in seen:
                continue
            seen.add(current)
            for w in by_id[current]["warp_events"]:
                target = w["dest_map"]
                if (
                    target in by_id
                    and residential(target)
                    and by_id[target]["map_type"] == "MAP_TYPE_8"
                ):
                    todo.append(target)
        return sorted(seen)

    result = []
    for lid, m in sorted(towns.items()):
        grid = grids[lid]
        town = keys[m["id"]]
        entry = people.get(town)
        warps = {(w["x"], w["y"]): w["dest_map"] for w in m["warp_events"]}
        doors = {
            xy: dest
            for xy, dest in warps.items()
            if residential(dest) and not (lid == 488 and xy in {(39, 28), (39, 29)})
        }
        gym = next(
            (
                p
                for p, id in warps.items()
                if "GYM" in id or lid == 481 and "OAKS_LAB" in id
            ),
            None,
        )
        center = next(
            (
                p
                for p, id in warps.items()
                if "POKEMON_CENTER" in id or "BIRCHS_LAB" in id
            ),
            None,
        )
        origin = gym or center
        assert origin
        src = (origin[0], origin[1] + 1)
        assert not grid[src[1]][src[0]] & 0xC00
        routes = caminho(grid, src, warps)
        if lid == 488:
            # As duas casas da grade são a saída traseira da mesma residência.
            house = by_id[doors[38, 31]]
            for xy in [(39, 28), (39, 29)]:
                w = next(w for w in m["warp_events"] if (w["x"], w["y"]) == xy)
                assert w["dest_map"] == house["id"] and int(w["dest_warp_id"]) == 3
            rear = house["warp_events"][3]
            assert rear["dest_map"] == m["id"] and int(rear["dest_warp_id"]) == 8
            assert (rear["x"], rear["y"]) in caminho(grids["fundos"], (3, 8))
        templates = set()
        models = set()
        entries = []

        def face(x, y):
            return tuple(
                grid[y + dy][x + dx] & 1023
                for dx, dy in [(-1, 0), (1, 0), (-1, -1), (0, -1), (1, -1)]
            )

        for (x, y), dest in sorted(doors.items()):
            tile = grid[y][x] & 1023
            target = (x, y + 1)
            path = routes.get(target)
            direct = any(
                w["dest_map"] == m["id"]
                and (
                    m["warp_events"][int(w["dest_warp_id"])]["x"],
                    m["warp_events"][int(w["dest_warp_id"])]["y"],
                )
                == (x, y)
                for w in by_id[dest]["warp_events"]
            )
            entries.append(
                dict(
                    porta=[x, y],
                    modelo=hex(tile),
                    andares=(1 if lid == 637 else len(floors(dest))),
                    interiores=floors(dest),
                    volta=direct,
                    livre=not bool(grid[y + 1][x] & 0xC00),
                    passos=None if path is None else len(path),
                    trajeto=path,
                )
            )
            templates.add(face(x, y))
            models.add(tile)
        flags = []
        for y, row in enumerate(grid):
            for x, b in enumerate(row):
                if (x, y) in warps:
                    continue
                if b & 1023 in models or (
                    y > 0 and 0 < x < len(row) - 1 and face(x, y) in templates
                ):
                    flags.append([x, y, hex(b & 1023)])
        result.append(
            dict(
                cidade=m["name"],
                mapa=list(town),
                grade=lid,
                origem=list(origin),
                lider=entry["name"] if entry else None,
                escolha=entry["door"] if entry else None,
                portas=entries,
                alertas=flags,
            )
        )
    return result


def validate(data):
    assert len(data) == 25
    for t in data:
        assert not t["alertas"], (t["cidade"], t["alertas"])
        for d in t["portas"]:
            assert d["volta"] and d["livre"] and d["trajeto"] and d["andares"], (
                t["cidade"],
                d,
            )
        if t["lider"]:
            distance = min(d["passos"] for d in t["portas"])
            assert t["escolha"] in [
                d["porta"] for d in t["portas"] if d["passos"] == distance
            ], t["cidade"]


def table(data):
    lines = [
        "# Fachadas residenciais da L2",
        "",
        "Cada porta aparece como (x,y) · andares · passos. O ponto de partida é a calçada do ginásio, do laboratório em Pallet e Littleroot ou do Centro onde não há ginásio. A distância vai até a calçada da casa. A estrela identifica a família do líder. Os trajetos completos usam N, S, L e O no [inventário](inventario.json).",
        "",
        "| Grade | Cidade | Referência | Portas residenciais | Família |",
        "| --- | --- | --- | --- | --- |",
    ]
    for t in data:

        def coord(xy):
            return "(%d,%d)" % tuple(xy)

        desc = [
            f"{coord(d['porta'])} · {d['andares']} · {d['passos']}"
            + (" ★" if t["escolha"] == d["porta"] else "")
            for d in t["portas"]
        ]
        lines.append(
            f"| J{t['grade']} | {t['cidade'].removesuffix('_Frlg')} | {coord(t['origem'])} | {'<br>'.join(desc) or 'Sem residência'} | {t['lider'] or '—'} |"
        )
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    out = houses(ROOT / "Porymap/Journey-Gen1-4.zip")
    validate(out)
    Path(__file__).with_name("inventario.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False) + "\n"
    )
    Path(__file__).with_name("FACHADAS.md").write_text(table(out))
    print(
        len(out),
        "localidades,",
        sum(len(t["portas"]) for t in out),
        "fachadas,",
        sum(bool(t["lider"]) for t in out),
        "famílias",
    )
