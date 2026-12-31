"""Divisas com troca de banco gráfico nas ROMs Gen 1–4."""
from pathlib import Path
from struct import unpack_from
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/porymap"))
from campanha import Campaign, pointer

# Basta percorrer uma orientação de cada par recíproco.
DIRECTIONS = {"right": ("L", "left"), "down": ("S", "up"), "dive": ("Dive", "emerge")}


def name(game, key):
    return game.names[key].removeprefix("JourneyAtlas")


def contacts(game, a, b, d, offset):
    def grid(k):
        data = game.data
        layout = game.layouts[game.lids[k]]
        w, h = unpack_from("<II", data, layout)
        start = pointer(data, layout + 12)
        return w, h, unpack_from(f"<{w*h}H", data, start)

    w, h, left = grid(a)
    W, H, right = grid(b)
    size, other = (h, H) if d == "L" else (w, W)
    for i in range(max(0, offset), min(size, offset + other)):
        x, y, u, v = (w-1, i, 0, i-offset) if d == "L" else (i, h-1, i-offset, 0)
        p, q = left[w*y+x], right[W*v+u]
        if (p | q) & 0xC00 == 0:
            yield (x, y, u, v), (p >> 12, q >> 12)


def inventory(data):
    game = Campaign(data)
    ids = {v: k for k, v in game.ids.items()}
    banks = {k: unpack_from("<II", data, game.layouts[game.lids[k]]+16) for k in game.headers}
    links = {}
    for a in game.headers:
        for link in game.map(a)["connections"] or []:
            b = ids[link["map"]]
            if banks[a] == banks[b]:
                continue
            key = (a, link["direction"], b)
            if key in links:
                raise ValueError(f"Conexão repetida {key}")
            links[key] = link["offset"]
    rows = {}
    for (a, direction, b), offset in sorted(links.items()):
        if direction not in DIRECTIONS:
            back = {v[1]: k for k, v in DIRECTIONS.items()}[direction]
            if (b, back, a) not in links:
                raise ValueError(f"Sem conexão recíproca entre {a} e {b}")
            continue
        d, reverse = DIRECTIONS[direction]
        back = links[b, reverse, a]
        key = f"{name(game, a)}-{d}-{name(game, b)}"
        if key in rows:
            raise ValueError(key)
        cells = [] if d == "Dive" else list(contacts(game, a, b, d, offset))
        # Na ligação fechada de Saffron e Rota 6 os dois offsets não
        # coincidem. Só aceitar assim se o contato inverso também for fechado.
        if back != -offset and (cells or d == "Dive" or any(contacts(game, a, b, d, -back))):
            raise ValueError((key, offset, back))
        water = [p for p, z in cells if z == (1, 1)]
        options = water or [p for p, z in cells]
        rows[key] = dict(origin=list(a), target=list(b), direction=d, offset=offset, back=back,
                         banks=[list(banks[a]), list(banks[b])], count=len(cells),
                         mode="Dive" if d == "Dive" else "Surf" if water else "terra" if cells else "fechada",
                         choices=[list(p) for p in options])
    return rows


def rom(edition):
    return ROOT / f"roms/Pokemon-Journey-Gen1-4-{edition}.gba"


def table(rows):
    """TSV para localizar uma divisa sem abrir as capturas do mGBA."""
    header = "Par\tBanco A (primário/secundário)\tBanco B (primário/secundário)\tIda\tVolta\tCasas livres\tTipo"
    lines = [header]
    for name, row in sorted(rows.items()):
        banks = ["/".join(f"{addr:08X}" for addr in pair) for pair in row["banks"]]
        lines.append("\t".join(map(str, [name, *banks, row["offset"], row["back"], row["count"], row["mode"]])))
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    normal, hard = (inventory(rom(ed).read_bytes()) for ed in ("Normal", "Hard"))
    if normal != hard:
        raise SystemExit("As duas edições têm divisas diferentes.")
    sys.stdout.write(table(normal))
