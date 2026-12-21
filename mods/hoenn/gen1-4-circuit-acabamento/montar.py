"""Acabamento dos apartamentos e do Centro de Circuit Town após o #347."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def build(base, out):
    sys.path.insert(0, str(ROOT / "tools/porymap"))
    import migrar

    raw = migrar.pair(base)
    expected = json.loads(
        (HERE.parent / "gen1-4-circuit-marcador/manifest.json").read_bytes()
    )
    if any(
        sha256(data).hexdigest() != expected[ed]["rom_sha256"]
        for ed, data in raw.items()
    ):
        raise ValueError("Usar a base do #347")
    archive = base / migrar.ARCHIVE.name
    with TemporaryDirectory() as tmp:
        project = Path(tmp)
        with ZipFile(archive) as z:
            z.extractall(project)
        # Manter a porta animada e unir o revestimento à soleira.
        rows = []
        for x in (5, 29):
            rows.extend(
                (
                    (x, 9, 0x690, 0x73B),
                    (x - 1, 10, 0x6C1, 0x6B9),
                    (x + 1, 10, 0x6C2, 0x6B9),
                )
            )
        # A fileira superior do Centro tem os dois cantos sobre grama.
        for i, old in enumerate((0x3004, 0x3004, 0x3008, 0x3009, 0x3008)):
            rows.append((12 + i, 6, old, 0x317B + i))
        common["edit"](project, 432, "CircuitTownNorth", rows)
        # Alterar só os dois objetos da sala da família na origem 32.
        path = project / "data/maps/CircuitTownFamilyLiving/map.json"
        room = json.loads(path.read_bytes())
        for obj, (gfx, y, x2, y2) in zip(
            room["object_events"][2:], ((293, 4, 9, 3), (389, 5, 8, 4)), strict=True
        ):
            if (obj["graphics_id"], obj["x"], obj["y"]) != (
                f"OBJ_EVENT_GFX_{gfx}",
                3,
                y,
            ):
                raise ValueError("Conferir a posição do professor e da bolsa")
            obj.update(x=x2, y=y2)
        path.write_text(json.dumps(room, indent=2, ensure_ascii=False) + "\n")
        migrar.build(project, out, raw, archive)


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]))
