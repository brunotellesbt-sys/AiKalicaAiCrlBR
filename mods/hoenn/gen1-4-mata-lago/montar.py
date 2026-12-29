"""Pintar o fundo sul da Rota 120 e projetar o mesmo recorte na 121."""

import json
import sys
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from struct import pack, pack_into, unpack_from
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools" / sub) for sub in ("porymap", "hoenn")]
from campanha import Campaign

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


def paint(project, game):
    # A grade jogável de J36 acaba na linha 99. Abrir as oito fileiras de
    # fundo numa cópia temporária para editar o recorte com os bancos reais.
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
    with grid.open("ab") as out:
        for y in range(100, 108):
            for x in range(40):
                leaves = border[2 * (y % 2) + x % 2]
                old = tile(game, records, x, y, border)
                out.write(pack("<H", old))
                new = old
                if y == 100 and 9 <= x <= 14:
                    # Duas casas de água seguiam para sul além da antiga quina.
                    new = (0xCE, 0xCE, 0xCE, 0xD8, 0xD9, 0xD9)[x - 9]
                elif y == 101 and x >= 12:
                    new = 0x0E
                elif y in (102, 103) and x >= 14:
                    new = leaves
                if old != new:
                    rows.append((x, y, old, new))
    row["height"] = 108
    index.write_text(json.dumps(desc, indent=2) + "\n")
    common["edit"](project, lid, game.names[WEST], rows)
    return grid.read_bytes()[40 * 100 * 2 :]


def apply_view(game, view):
    """Projetar a faixa editada nas duas câmeras sem mover nenhuma tabela."""
    raw = bytearray(game.data)

    def read(x, y):
        return unpack_from("<H", view, 2 * (40 * (y - 100) + x))[0]

    def project_camera(key, dx, dy):
        records = {bounds: (ref, pos) for bounds, ref, pos in bands(game, key)}
        left, right = max(-7, 14 + dx), 39 + dx
        leaves, _ = records[left, right, 104 + dy, 107 + dy]
        assert leaves < 0x8000

        def write(bounds, x1, x2, y1, y2, ref):
            _, position = records[bounds]
            pack_into(
                "<4BH",
                raw,
                position - 4,
                max(0, x1 + dx + 7),
                x2 + dx + 7,
                y1 + dy + 7,
                y2 + dy + 7,
                ref,
            )

        # A fileira do meio e a base das árvores grandes agora continuam
        # o padrão das folhas de baixo. Na 120 sobra uma faixa para as
        # três copas abaixo do penhasco. A 121 não enxerga essa ponta.
        def line(y):
            return left, right, y + dy, y + dy

        write(line(101), 12, 39, 101, 101, 0x8000 | read(12, 101))
        if key == WEST:
            write((14, 14, 100, 100), 12, 12, 100, 100, 0x8000 | read(12, 100))
            write((15, 37, 100, 100), 13, 37, 100, 100, 0x8000 | read(13, 100))
            write(line(102), 12, 39, 102, 103, leaves)
            write(line(103), 9, 11, 100, 100, 0x8000 | read(9, 100))
        else:
            for y in (102, 103):
                write(line(y), 12, 39, y, y, leaves)

    for camera in CAMERAS:
        project_camera(*camera)
    result = bytes(raw)
    updated = Campaign(result)
    for key, dx, dy in CAMERAS:
        records = list(bands(updated, key))
        border = unpack_from("<4H", updated.layout(updated.lids[key])[2])
        for y in range(100, 108):
            for x in range(max(0, -7 - dx), 40):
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
        view = paint(editor, Campaign(pair["Normal"]))
        if preview is not None:
            copytree(editor, preview)
        final = {ed: apply_view(Campaign(data), view) for ed, data in pair.items()}
        migrar.export(after, final)
        if changes := migrar.differences(before, after):
            raise ValueError(changes)
        migrar.save_pair(out, pair, final, [], after)
        (out / "montagem/fundo.bin").write_bytes(view)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
