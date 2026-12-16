"""Leitura de desníveis sem modificar jogo ou bateria. Execute na raiz da revisão 1d7b7f47."""

import csv
import hashlib
import json
import os
import struct
from collections import Counter, deque
from pathlib import Path

ROMS = Path(os.environ.get("IA4_ROMS_256", "roms"))
OUT = Path(__file__).resolve().parent
D = [("leste", 1, 0), ("oeste", -1, 0), ("norte", 0, -1), ("sul", 0, 1)]


def rows(path):
    with Path(path).open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def export(name, lines):
    with (OUT / (name + ".tsv")).open("w") as f:
        w = csv.DictWriter(
            f, fieldnames=list(lines[0]), delimiter="\t", lineterminator="\n"
        )
        w.writeheader()
        w.writerows(lines)


def scan(ed):
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    data = (ROMS / name).read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    assert (
        sha
        == json.loads(
            Path("mods/hoenn/gen1-4-lavender-norte/manifest.json").read_text()
        )[ed]["rom_sha256"]
    )

    def u32(i):
        return struct.unpack_from("<I", data, i)[0]

    def ptr(i):
        p = u32(i) - 0x8000000
        assert 0 <= p < len(data), (hex(i), hex(p))
        return p

    # Confirmar a tabela de GetLedgeJumpDirection e os quatro predicados desta compilação.
    for i in range(4):
        fn = ptr(ptr(0x12F68C) + 16 + 4 * (3 - i)) - 1
        assert struct.unpack_from("<6H", data, fn) == (
            0x600,
            0xE00,
            0x3838 + i,
            0x4243,
            0x4158,
            0x4770,
        )
    assert u32(ptr(0x152108) + 60) == 511 and u32(ptr(0x152108) + 100) == 255
    lot = {
        (int(r["group"]), int(r["number"])): r["map_id"]
        for r in rows("Aqui/provas-gen1-4/ia4/mapas/indices.tsv")
    }
    assert len(lot) == 166
    names = {
        (int(r["grupo"]), int(r["numero"])): r["mapa"]
        for r in rows("Aqui/provas-gen1-4/ia3/fechamento/registro.tsv")
    }
    assert len(names) == 2047 and set(lot) <= names.keys()
    maps = []
    events = []

    def inspect_map(g, n, title):
        header = ptr(ptr(0x1516C90 + g * 4) + 4 * n)
        layout = ptr(header)
        width, height = struct.unpack_from("<II", data, layout)
        assert 0 < width * height < 1000000
        words = struct.unpack_from(f"<{width * height}H", data, ptr(layout + 12))
        fr = data[layout + 24] != 0
        cut, stride = (640, 4) if fr else (512, 2)

        def kind(tile):
            attr = ptr(ptr(layout + (16 if tile < cut else 20)) + 16)
            pos = attr + stride * (tile if tile < cut else tile - cut)
            return data[pos]  # Os quatro predicados usam somente o byte baixo.

        behaviors = {t: kind(t) for t in {m & 1023 for m in words}}
        hits = [
            (i, behaviors[m & 1023] - 56)
            for i, m in enumerate(words)
            if 56 <= behaviors[m & 1023] <= 59
        ]
        warps = []
        if hits and 0x08000000 <= u32(header + 4) < 0x0A000000:
            ev = ptr(header + 4)
            for j in range(data[ev + 1]):
                x, y = struct.unpack_from("<hh", data, ptr(ev + 8) + 8 * j)
                warps.append((x, y))
        base = {"grupo": g, "numero": n, "mapa": title, "id_ia4": lot.get((g, n), "")}
        maps.append(
            dict(**base, largura=width, altura=height, corte=cut, saltos=len(hits))
        )

        def tile(x, y):
            if 0 <= x < width and 0 <= y < height:
                return words[y * width + x]
            return 0xC00

        def clear(a, b):
            return not tile(a, b) & 0xC00

        # Contornar treinadores e o item em Victory Road. As posições fixas são
        # só sugestões de busca. Cada passo é validado no mGBA.
        avoid = {
            (24, 43): {(27, 34), (33, 22), (40, 26), (29, 17), (32, 17)},
            (24, 44): {(37, 12), (26, 16)},
            (24, 45): {(35, 22), (43, 14)},
        }.get((g, n), set())

        def walkback(start, end):
            if not (clear(*start) and clear(*end)):
                return -2
            # Guardar a altura ao cruzar 15. Uma mesma coordenada pode estar
            # sobre a ponte ou sob ela. A escada 0 permite mudar de nível.
            state = (start, tile(*start) >> 12)
            q = deque([state])
            steps = {state: ""}
            while q:
                state = q.popleft()
                xy, level = state
                if xy == end:
                    return steps[state]
                for direction, dx, dy in D:
                    nxt = xy[0] + dx, xy[1] + dy
                    if (nxt != end and nxt in avoid) or nxt in warps or not clear(*nxt):
                        continue
                    word = tile(*nxt)
                    z = word >> 12
                    if z == 1 and (g, n) != (24, 45):
                        continue
                    surf = (g, n) == (24, 45) and {level, z} == {1, 3}
                    if level and z not in (0, 15, level) and not surf:
                        continue
                    if 56 <= behaviors[word & 1023] <= 59:
                        continue
                    node = (nxt, level if z == 15 else z)
                    if node in steps:
                        continue
                    steps[node] = steps[state] + direction[0].upper()
                    q.append(node)
            return -1

        for i, h in hits:
            direction, dx, dy = D[h]
            x, y = i % width, i // width
            start = x - dx, y - dy
            end = x + dx, y + dy
            back = walkback(end, start)
            events.append(
                dict(
                    **base,
                    x=x,
                    y=y,
                    sentido=direction,
                    bloco=hex(words[i]),
                    caminho=back if isinstance(back, str) else "",
                    retorno_estatico=back if isinstance(back, int) else len(back),
                )
            )

    for (g, n), title in names.items():
        inspect_map(g, n, title)
    print(
        ed,
        len(maps),
        len(events),
        sum(bool(r["id_ia4"]) for r in events),
        Counter(r["sentido"] for r in events),
        Counter(r["retorno_estatico"] < 0 for r in events),
    )
    return maps, events


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Execute sem -O")
    n = scan("Normal")
    h = scan("Hard")
    assert n == h
    export("mapas", n[0])
    export("saltos", n[1])
