"""Pintar o fundo sul da Rota 120 e projetar o mesmo recorte na 121."""

import json
import sys
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from struct import iter_unpack, pack, pack_into, unpack_from
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools" / sub) for sub in ("porymap", "hoenn")]
from campanha import Campaign, pointer

BASE = HERE.parent / "gen1-4-limites-costa"
coast = run_path(str(BASE / "montar.py"))
common = coast["common"]
DIRECTORY = coast["DIRECTORY"]
WEST, EAST = (0, 35), (0, 36)
CAMERAS = ((WEST, 0, 0), (EAST, -40, -80))


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def bands(game, key):
    """Ler só os registros da câmera do layout ativo."""
    layout = 0x08000000 + game.layouts[game.lids[key]]
    for index in range(len(coast["BANDS"])):
        address, offset, size = unpack_from("<IHH", game.data, DIRECTORY + 8 * index)
        if address == layout:
            for i in range(DIRECTORY + offset, DIRECTORY + offset + size, 6):
                x1, x2, y1, y2, art = unpack_from("<4BH", game.data, i)
                yield (x1 - 7, x2 - 7, y1 - 7, y2 - 7), art, i + 4
            return
    raise ValueError(f"Câmera ausente em {key}")


def tile(game, records, x, y, border):
    for (a, b, c, d), ref, _ in records:
        if a <= x <= b and c <= y <= d:
            if ref & 0x8000:
                return ref & 0x7FFF
            idx = (x + 7) % 2 + 2 * ((y + 7) % 2)
            return unpack_from("<H", game.data, DIRECTORY + ref + 2 * idx)[0]
    return border[x % 2 + 2 * (y % 2)]


# Quatro espaços vazios no banco comum das duas rotas. A quina combina a
# linha de sombra da margem vertical com a curva baixa da margem sul.
BANK = 0x10B9050
SHADE, GRASS, RIDGE, TOE = 0x1A2, 0x1B6, 0x1E3, 0x13F
ART = "data/tilesets/primary/p10b9050/metatiles.bin"


def add_shade(game):
    """Combinar quadrantes de 8 px do próprio banco sem alterar os originais."""
    raw = bytearray(game.data)
    start = pointer(raw, BANK + 12)
    # O banco é compartilhado. Não mudar a aparência de nenhuma grade
    # nem de uma borda caso uma nova base já use esses índices.
    slots = {SHADE, GRASS, RIDGE, TOE}
    for lid, layout in game.layouts.items():
        if pointer(raw, layout + 16) == BANK:
            _, field, edge, *_ = game.layout(lid)
            if any(w & 0x3FF in slots for (w,) in iter_unpack("<H", field + edge)):
                raise ValueError(f"Bloco da margem já usado em J{lid}")

    def words(index):
        return list(unpack_from("<8H", raw, start + 16 * index))

    curve = words(0xDA)
    curve[1] = words(0xCB)[1]
    curve[5] = words(0xCB)[7]
    curve[3] = words(0xCB)[1]
    # A paleta 2 dá o tom de grama sombreada ao perfil de pedra.
    # O bit 10 espelha o quadrante que acompanha a diagonal.
    turf = words(0x01)
    turf[5], turf[7] = 0x2050, 0x246B
    ridge = words(0x01)
    ridge[0] = ridge[2] = 0x21DA
    ridge[4:] = [0x3050, 0x304D, 0x3070, 0x305D]
    # Arredondar o pé do segundo degrau com a ponta de 0x7D espelhada.
    toe = words(0x74)
    toe[2] = words(0x7D)[3] ^ 0x400
    for mid, block in [(SHADE, curve), (GRASS, turf), (RIDGE, ridge), (TOE, toe)]:
        if any(words(mid)):
            raise ValueError(f"Bloco ocupado {mid:#x}")
        pack_into("<8H", raw, start + 16 * mid, *block)
    return bytes(raw)


WIDTH = 48


def paint(project, game):
    # Abrir a margem e os primeiros oito blocos da rota vizinha no
    # mesmo plano de trabalho. Só as linhas virtuais voltam para a ROM.
    index = project / "data/layouts/layouts.json"
    desc = json.loads(index.read_bytes())
    lid = game.lids[WEST]
    row = next(v for v in desc["layouts"] if v["id"] == f"LAYOUT_J{lid}")
    assert (row["width"], row["height"]) == (40, 100)
    grid = project / row["blockdata_filepath"]
    border = unpack_from("<4H", (project / row["border_filepath"]).read_bytes())
    assert border == coast["SCRUB"]
    records = list(bands(game, WEST))
    rows = []
    original = grid.read_bytes()
    _, east, *_ = game.layout(game.lids[EAST])
    with grid.open("wb") as out:
        for y in range(100):
            out.write(original[80 * y : 80 * (y + 1)])
            if y < 80:
                out.write(pack("<8H", *(border[2 * (y % 2) : 2 * (y % 2) + 2] * 4)))
            else:
                pos = (y - 80) * 160
                out.write(east[pos : pos + 16])
        for y in range(100, 108):
            for x in range(WIDTH):
                leaves = border[2 * (y % 2) + x % 2]
                old = tile(game, records, x, y, border)
                out.write(pack("<H", old))
                new = old
                if y == 100 and 9 <= x <= 14:
                    new = (0xCE, 0xCE, 0xCE, 0xD8, 0xD9, 0xD9)[x - 9]
                elif y == 100 and 38 <= x <= 41:
                    new = (SHADE, GRASS, RIDGE, 0x7D)[x - 38]
                elif y == 100 and x in (43, 44):
                    new = (TOE, 0x7D)[x - 43]
                elif y == 101 and 12 <= x <= 39:
                    new = 0x0E
                elif y in (102, 103) and 14 <= x <= 39:
                    new = leaves
                if old != new:
                    rows.append((x, y, old, new))
    row.update(width=WIDTH, height=108)
    index.write_text(json.dumps(desc, indent=2) + "\n")
    common["edit"](project, lid, game.names[WEST], rows)
    return grid.read_bytes()[WIDTH * 100 * 2 :]


def apply_view(game, view):
    """Projetar o desenho nos registros da mata das duas câmeras."""
    raw = bytearray(add_shade(game))

    def read(x, y):
        return unpack_from("<H", view, 2 * (WIDTH * (y - 100) + x))[0]

    def project_camera(key, dx, dy):
        # Estes registros do #360 estão em sequência nas duas câmeras.
        records = {bounds: (ref, pos) for bounds, ref, pos in bands(game, key)}
        left, right = max(-7, 14 + dx), 39 + dx
        leaves, _ = records[left, right, 104 + dy, 107 + dy]

        def stamp(x, y, slot):
            # Reutilizar as antigas estampas de árvore grande, exclusivas
            # destas duas vistas. A paridade da câmera começa em (7,7).
            ref, _ = records[left, right, slot + dy, slot + dy]
            assert ref < 0x8000
            for i in range(2):
                for j in range(2):
                    offset = ((x + i + 7) % 2 + 2 * ((y + j + 7) % 2)) * 2
                    pack_into("<H", raw, DIRECTORY + ref + offset, read(x + i, y + j))
            return ref

        corner = stamp(38, 100, 101)
        cliff = stamp(40, 100, 102)
        step = stamp(43, 100, 103)
        strips = [
            (9, 11, 100, 100, None),
            (12, 12, 100, 100, None),
            (13, 37, 100, 100, None),
            (38, 39, 100, 101, corner),
            (12, 37, 101, 101, None),
            (12, 39, 102, 107, leaves),
            (40, 41, 100, 100, cliff),
            (43, 44, 100, 101, step),
            (40, 40, 101, 107, None),
            (41, 45, 100, 107, 0x8000 | read(42, 100)),
        ]
        positions = [
            pos
            for (a, b, c, d), (ref, pos) in records.items()
            if 100 + dy <= c <= d <= 107 + dy and b <= 45 + dx
        ]
        visible = [r for r in strips if r[1] + dx >= -7]
        if key == EAST:
            # Sobra um registro na 121 por causa do recorte a oeste.
            visible.remove((12, 39, 102, 107, leaves))
            visible.extend([(12, 39, 102, 103, leaves), (12, 39, 104, 107, leaves)])
        for (a, b, c, d, ref), pos in zip(visible, positions, strict=True):
            if ref is None:
                ref = 0x8000 | read(a, c)
            pack_into(
                "<4BH",
                raw,
                pos - 4,
                max(0, a + dx + 7),
                b + dx + 7,
                c + dy + 7,
                d + dy + 7,
                ref,
            )

    for camera in CAMERAS:
        project_camera(*camera)
    result = bytes(raw)
    updated = Campaign(result)
    for key, dx, dy in CAMERAS:
        records = list(bands(updated, key))
        border = unpack_from("<4H", updated.layout(updated.lids[key])[2])
        for y in range(100, 108):
            for x in range(max(0, -7 - dx), WIDTH):
                if tile(updated, records, x + dx, y + dy, border) != read(x, y):
                    raise ValueError(f"Divergência do Porymap em {key} ({x},{y})")
    return result


def build(base, out, preview=None):
    from shutil import copytree

    import migrar

    pair = migrar.pair(base)
    previous = json.loads((BASE / "manifest.json").read_bytes())
    for ed, data in pair.items():
        if sha256(data).hexdigest() != previous[ed]["rom_sha256"]:
            raise ValueError("Usar Normal e Hard do #360")
    with TemporaryDirectory() as tmp:
        before, editor, after = [
            Path(tmp) / path for path in ("base", "editor", "final")
        ]
        migrar.export(before, pair)
        migrar.check_archive(before, base / migrar.ARCHIVE.name)
        copytree(before, editor)
        game = Campaign(pair["Normal"])
        start = pointer(game.data, BANK + 12)
        bank = editor / ART
        bank.write_bytes(add_shade(game)[start : start + bank.stat().st_size])
        view = paint(editor, game)
        if preview is not None:
            copytree(editor, preview)
        final = {ed: apply_view(Campaign(data), view) for ed, data in pair.items()}
        migrar.export(after, final)
        changes = migrar.differences(before, after)
        if changes != {ART} or (after / ART).read_bytes() != bank.read_bytes():
            raise ValueError(changes)
        migrar.save_pair(out, pair, final, changes, after)
        (out / "montagem/fundo.bin").write_bytes(view)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
