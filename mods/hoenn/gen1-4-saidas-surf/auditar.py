"""Confrontar os traços azuis do Atlas com a grade de Surf das ROMs Gen 1–4."""

from collections import defaultdict, deque
from pathlib import Path
from runpy import run_path
from struct import iter_unpack
import json

HERE = Path(__file__).resolve().parent
layer = run_path(str(HERE / "montar.py"))
reefs = run_path(str(HERE.parent / "gen1-4-mar-aberto/recifes.py"))
from atlas_journey import read
from campanha import Campaign
from gen1_4_downloads import rom_at_layer


def corridor(graph, origin, target):
    # Entre dois pixels contíguos, admitir a travessia de um mapa nativo
    # e de uma faixa curta do Atlas. Não aceitar uma volta pelo arquipélago.
    queue = deque([[i] for i in sorted(origin)])
    visited = set(origin)
    while queue:
        path = queue.popleft()
        if path[-1] in target:
            return ["%d.%d" % k for k, _ in path]
        if len(path) < 4:
            for nxt in sorted(graph[path[-1]] - visited):
                visited.add(nxt)
                queue.append(path + [nxt])
    return []


def inspect(raw):
    game = Campaign(raw)
    # Mesma tabela de origens do GPS. Os mapas nativos não usam a
    # projeção 8:1 e só participam como pontes entre trechos do Atlas.
    origins = {
        divmod(mid, 256): (ox, oy)
        for mid, ox, oy, w, h in iter_unpack("<HhhBB", raw[0x4DF478:0x4E0520])
    }
    surface = {
        k
        for k in origins
        if game.names[k].startswith("JourneyAtlas") and "Dive" not in game.names[k]
    }
    background = reefs["background"](raw)
    edges = reefs["links"](game)
    relevant = surface | {
        j for (k, p), others in edges.items() if k in surface for j, q in others
    }
    bodies = {}
    graph = defaultdict(set)
    live = set()
    for k in sorted(relevant):
        water = {
            (x, y)
            for y, row in enumerate(layer["grid"](game, k))
            for x, t in enumerate(row)
            if t & 0xFC00 == 0x1000
        }
        for obj in game.map(k)["object_events"]:
            if obj.get("movement_type") in (
                "MOVEMENT_TYPE_7",
                "MOVEMENT_TYPE_8",
                "MOVEMENT_TYPE_9",
                "MOVEMENT_TYPE_10",
            ):
                water.discard((obj["x"], obj["y"]))
        for part in reefs["groups"](water):
            body = (k, min(part))
            if part - background[k]:
                live.add(body)
            for pt in part:
                bodies[k, pt] = body
    for p, others in edges.items():
        if p in bodies:
            graph[bodies[p]].update(bodies[q] for q in others if q in bodies)
    # Uma mancha sem nenhuma célula de jogo é mar de fundo.
    pending = list(live)
    while pending:
        extra = graph[pending.pop()] - live
        pending.extend(extra)
        live.update(extra)
    sea = {(i % 224, i // 224) for i, color in enumerate(read(raw, 1)) if color == 2}
    pixels = {}
    owners = defaultdict(set)
    for (k, pt), body in bodies.items():
        if k in surface and body in live:
            x, y = pt
            u, v = origins[k]
            pixel = ((u + x) // 8, (v + y) // 8)
            if pixel in sea:
                pixels[k, pt] = pixel
                owners[pixel].add(body)
    contiguous = set()
    for (k, pt), pixel in pixels.items():
        neighbors = [(k, q) for q in reefs["adjacent"](pt)]
        neighbors.extend(edges.get((k, pt), ()))
        for nb in neighbors:
            q = pixels.get(nb)
            if q and q != pixel:
                contiguous.add((pixel, q))
    direct = 0
    via = []
    for x, y in sorted(owners):
        for q in [(x + 1, y), (x, y + 1)]:
            if q not in owners:
                continue
            if ((x, y), q) in contiguous:
                direct += 1
            else:
                via.append(
                    dict(
                        de=[x, y],
                        para=list(q),
                        caminho=corridor(graph, owners[x, y], owners[q]),
                    )
                )
    # Expor separadamente células de mapas nativos, símbolos e mergulho.
    rest = [
        dict(
            inicio=list(map(min, zip(*part))),
            fim=list(map(max, zip(*part))),
            pixels=len(part),
        )
        for part in reefs["groups"](sea - owners.keys())
    ]
    return dict(
        superficie=len(surface),
        azul=len(sea),
        projetados=len(owners),
        pares_diretos=direct,
        via_mapa=via,
        fora_da_projecao=sorted(rest, key=lambda r: r["inicio"]),
    )


if __name__ == "__main__":
    for ed in ("Normal", "Hard"):
        rom = rom_at_layer(layer["ROOT"], ed, HERE.name)
        report = inspect(rom)
        if ed == "Normal":
            first = report
            print(json.dumps(report, indent=2))
        if report != first or not all(pair["caminho"] for pair in report["via_mapa"]):
            raise SystemExit("Passagem a revisar em " + ed)
