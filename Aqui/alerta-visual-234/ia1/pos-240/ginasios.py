"""Auditoria estática do #235. Executar na raiz do checkout do #240."""

import hashlib
import json
import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, "Aqui/provas-gen1-4/ia4/ginasios")
from planta import GEOMETRY, Cart, sightlines

roms = Path("roms")
out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
out.mkdir(exist_ok=True, parents=True)
proof = Path(sys.argv[2]) if len(sys.argv) > 2 else out / "ginasios"
labels = [
    "Lavender",
    "Lilycove",
    "Ever Grande",
    "Fallarbor",
    "Slateport",
    "Six Island",
    "Three Island",
    "Subsolo de Oak",
]
records = {}
result = {}


def digest(d):
    return hashlib.sha256(d).hexdigest()


def direction(a, b):
    x, y = b[0] - a[0], b[1] - a[1]
    assert (x == 0) != (y == 0)
    return (x > 0) - (x < 0), (y > 0) - (y < 0)


for ed in ("Normal", "Hard"):
    data = (roms / f"Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes()
    cart = Cart(data)
    summary = result[ed] = dict(sha256=digest(data), salas=[])
    for index, key in enumerate(GEOMETRY):
        r = json.loads((proof / ed / f"{key.lower()}.json").read_bytes())
        assert r["rom_sha256"] == summary["sha256"] and r["edition"] == ed
        assert r["leader"] == key and r["leader_trainer"] == 1760 + index
        assert r["reward_after_outside_continue"] and r["badge_and_tm_received"]
        assert r["steps_back_before_door"] == r["steps_to_leader"] - 1
        assert r["save_continue_at"] in r["walked_route"]
        room = cart.room((87, index))
        width, height, start, warps = room
        assert r["interior"] == [87, index]
        path = r["walked_route"]
        mask = [cart.walkable(room, x, y) for y in range(height) for x in range(width)]
        cells = [tuple(path[0])]
        directions = ""
        for a, b in zip(path, path[1:]):
            dx, dy = direction(a, b)
            directions += {(1, 0): "L", (-1, 0): "O", (0, 1): "S", (0, -1): "N"}[dx, dy]
            while cells[-1] != tuple(b):
                x, y = cells[-1]
                cells.append((x + dx, y + dy))
                assert len(cells) <= width * height
        assert len(cells) == r["steps_to_leader"] + 1 and all(
            cart.walkable(room, *p) for p in cells
        )
        beams = sightlines(cart, index, r)
        assert len(beams) == 4
        for trainee in r["students"]:
            assert tuple(trainee["trigger"]) in cells
        header = cart.ptr(cart.ptr(0x1516C90 + 87 * 4) + index * 4)
        leader = cart.ptr(cart.ptr(header + 4) + 4)
        pos = struct.unpack_from("<hh", data, leader + 4)
        assert (pos[0], pos[1] + 1) == cells[-1], (pos, cells[-1])
        assert tuple(warps[0][:2]) == cells[0]
        normal = (
            directions.translate(str.maketrans("LO", "OL"))
            if directions[1] == "L"
            else directions
        )
        item = dict(
            local=labels[index],
            grupo=87,
            mapa=index,
            lider=key,
            passos=len(cells) - 1,
            curvas=len(directions) - 1,
            direcoes=directions,
            sem_espelho=normal,
            percurso=path,
            treinadores=beams,
            livres=sum(mask),
            colisoes=digest(bytes(mask)),
            terreno=digest(data[start : start + width * height * 2]),
        )
        summary["salas"].append(item)
        drawing = (width, height, mask, beams, pos, path, item)
        if ed == "Normal":
            records[index] = drawing
        else:
            assert records[index] == drawing
g = result["Normal"]["salas"]
assert {r["sem_espelho"][:4] for r in g} == {"NONL"}
assert g[4]["sem_espelho"] == g[7]["sem_espelho"]
assert g[1]["sem_espelho"] == g[6]["sem_espelho"][:7]
print([(v["lider"], v["direcoes"], v["passos"]) for v in g])
(out / "Ginasios-235.json").write_text(
    json.dumps(result, ensure_ascii=False, indent=2) + "\n"
)
sheet = Image.new("RGB", (1550, 1290), "#f6f5f1")
draw = ImageDraw.Draw(sheet)


def label(x, y, t, n=18, b=False, c="#172e40"):
    font = ImageFont.truetype("DejaVuSans-Bold.ttf" if b else "DejaVuSans.ttf", n)
    draw.text((x, y), t, fill=c, font=font)


label(32, 20, "Gen 1–4   /   Comparação dos oito ginásios extras", 34, True)
label(
    34,
    72,
    "PR #240   ·   Normal 30315563 e Hard 1e27b76e   ·   Portas, colisões, treinadores e trajetos coincidem nas duas edições.",
    20,
)
for x, c, t in [
    (36, "#146295", "Percurso"),
    (220, "#e08829", "Visão de cada treinador"),
    (556, "#7d398d", "Líder"),
    (665, "#27845c", "Entrada"),
    (802, "#b9c0c6", "Obstáculo"),
]:
    draw.rectangle((x, 118, x + 15, 133), fill=c)
    label(x + 24, 112, t, 18)
for i, (w, h, mask, beams, leader, path, r) in records.items():
    x = 30 + 375 * (i % 4)
    y = 158 + 469 * (i // 4)
    draw.rounded_rectangle((x, y, x + 363, y + 454), radius=12, fill="white")
    label(x + 17, y + 11, r["local"], 21, True)
    label(
        x + 17,
        y + 43,
        f"{r['lider'].title()}   ·   {r['passos']} passos   ·   {r['curvas']} curvas",
        17,
    )
    ox = x + (363 - w * 5) // 2
    oy = y + 74 + (326 - h * 5) // 2

    def pt(point):
        return (ox + point[0] * 5 + 2, oy + point[1] * 5 + 2)

    for j, ok in enumerate(mask):
        if not ok:
            u, v = pt((j % w, j // w))
            draw.rectangle((u - 2, v - 2, u + 2, v + 2), fill="#b9c0c6")
    draw.line([pt(z) for z in path], fill="#146295", width=3)
    for a, b in beams:
        draw.line([pt(a), pt(b)], fill="#e08829", width=2)
        u, v = pt(a)
        draw.ellipse((u - 3, v - 3, u + 3, v + 3), fill="#bf5e1e")
    for point, col in [(leader, "#7d398d"), (path[0], "#27845c")]:
        u, v = pt(point)
        draw.ellipse((u - 5, v - 5, u + 5, v + 5), fill=col)
    label(
        x + 17,
        y + 412,
        "  ".join("↑↓←→"["NSOL".index(a)] for a in r["direcoes"]),
        20,
        True,
        "#146295",
    )
label(
    34,
    1110,
    "Os oito trajetos começam com a mesma sequência de quatro direções se desconsiderarmos o espelhamento.",
    22,
    True,
)
label(
    34,
    1155,
    "Slateport e o subsolo de Oak espelham as nove direções. Three Island repete as sete de Lilycove antes de acrescentar duas.",
    20,
)
label(
    34,
    1193,
    "O traçado combina as colisões da ROM e os trajetos feitos no mGBA com o roteiro da IA 4. A IA 1 testou ida, volta e Continue.",
    18,
)
label(
    34,
    1227,
    "As distâncias e as larguras variam. O painel registra a situação antes do redesenho solicitado no alerta #235.",
    18,
)
sheet.save(out / "Ginasios-235.png")
