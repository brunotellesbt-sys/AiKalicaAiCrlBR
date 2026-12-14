"""Triagem dos casos 03 e 07–09 no interior dos mapas das duas edições."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from grupos import map_headers, pointer

ROCK = (0x348, 0x349, 0x350, 0x351)
GRASS = {0x008, 0x009, 0x010, 0x011, 0x0E7}
WATER = 0x12B


def rocks(tiles, w, h):
    """Deduz o canto superior esquerdo a partir de qualquer quadrante."""
    origins = set()
    for i, tile in enumerate(tiles):
        if tile in ROCK:
            k = ROCK.index(tile)
            origins.add((i % w - k % 2, i // w - k // 2))
    for x, y in sorted(origins):
        if x < 0 or y < 0 or x + 1 >= w or y + 1 >= h:
            yield x, y, None  # Atravessa a divisa, requer leitura do vizinho.
            continue
        offset = y * w + x
        yield x, y, tuple(tiles[offset + d] for d in (0, 1, w, w + 1))


def edges(tiles, w, h):
    """Agrupa trechos verticais de grama com água imediatamente a leste."""
    for x in range(w - 1):
        start = None
        for y in range(h):
            pos = y * w + x
            if tiles[pos] in GRASS and tiles[pos + 1] == WATER:
                if start is None:
                    start = y
            elif start is not None:
                yield x, start, y - 1
                start = None
        if start is not None:
            yield x, start, h - 1


def level_zero(cells, w, h):
    """Busca saídas a pé nas quatro direções."""
    for i, c in enumerate(cells):
        # Usar os 16 bits. Grama com elevação 3 ou 4 não reproduziu o erro.
        if c not in GRASS:
            continue
        x, y = i % w, i // w
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if not (0 <= x + dx < w and 0 <= y + dy < h):
                continue
            if 0x1128 <= cells[i + dx + w * dy] <= 0x112D:
                yield x, y, x + dx, y + dy


def inspect(raw):
    layouts = {(g, n): pointer(raw, header) for g, n, header in map_headers(raw)}
    secondary = pointer(raw, layouts[0, 30] + 20)
    primary = pointer(raw, layouts[37, 30] + 16)
    result = dict(sha256=sha256(raw).hexdigest(), mapas=len(layouts),
                  banco_rochas=0, banco_margens=0, completas=[],
                  incompletas=[], divisas=[], margens=[], saidas_nivel_zero=[])
    for (g, n), layout in layouts.items():
        rock_bank = pointer(raw, layout + 20) == secondary
        coast_bank = pointer(raw, layout + 16) == primary
        if not (rock_bank or coast_bank):
            continue
        w, h = struct.unpack_from("<II", raw, layout)
        offset = pointer(raw, layout + 12)
        if not w or not h or offset + w * h * 2 > len(raw):
            raise ValueError(f"Dimensões inválidas em {g}.{n}")
        cells = struct.unpack_from(f"<{w*h}H", raw, offset)
        tiles = [c & 0x3FF for c in cells]
        if rock_bank:
            result["banco_rochas"] += 1
            for x, y, quad in rocks(tiles, w, h):
                point = [g, n, x, y]
                if quad is None:
                    result["divisas"].append(point)
                elif quad == ROCK:
                    result["completas"].append(point)
                else:
                    result["incompletas"].append(point + [[hex(t) for t in quad]])
        if coast_bank:
            result["banco_margens"] += 1
            result["margens"].extend([g, n, x, a, b] for x, a, b in edges(tiles, w, h))
            for start_x, start_y, end_x, end_y in level_zero(cells, w, h):
                result["saidas_nivel_zero"].append([g, n, start_x, start_y, end_x, end_y])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("roms", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--reproduzir", action="store_true", help="Exigir a referência do #233")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    reference = json.loads((HERE / "referencia.json").read_bytes())
    errors = []
    for ed in ("Normal", "Hard"):
        rom = args.roms / f"Pokemon-Journey-Gen1-4-{ed}.gba"
        current = inspect(rom.read_bytes())
        (args.out / f"inventario-{ed}.json").write_text(json.dumps(current, indent=2) + "\n")
        print(ed, current["mapas"], "mapas", current["incompletas"], current["margens"])
        if args.reproduzir:
            if current != reference[ed]:
                errors.append(f"{ed} diverge da referência v13")
            continue
        for key in ("banco_rochas", "banco_margens", "mapas"):
            if current[key] < reference[ed][key]:
                errors.append(f"{ed} perdeu cobertura de {key}")
        for point in reference[ed]["completas"]:
            if point not in current["completas"]:
                errors.append(f"{ed} perdeu a pedra de controle {point}")
        for key in ("incompletas", "divisas", "margens", "saidas_nivel_zero"):
            if current[key]:
                errors.append(f"{ed} · {key} · {len(current[key])} ocorrência(s) a revisar")
    if errors:
        raise SystemExit("\n".join(errors))


if __name__ == "__main__":
    main()
