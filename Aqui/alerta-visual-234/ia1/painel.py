"""Agrupa as câmeras dos 17 usos e guarda as telas e baterias de cada edição."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from PIL import Image, ImageDraw


def panel(root, dest):
    table = Image.new("RGB", (576, 18 * 62), "#12242e")
    draw = ImageDraw.Draw(table)
    for col, ed in enumerate(("Normal", "Hard")):
        folder = root / ed
        labels = json.loads((folder / "depois/data.json").read_bytes())["cases"]
        assert len(labels) == 17
        x = 16 + col * 285
        draw.text((x, 15), f"{ed}     #230           0x117         SAVE antigo", fill="#bcf4de")
        with ZipFile(dest / f"{ed}.zip", "w", compression=ZIP_DEFLATED) as z:
            for file in sorted(folder.glob("*/*")):
                if file.suffix in (".png", ".sav", ".json"):
                    z.write(file, file.relative_to(folder).as_posix())
        old = json.loads((folder / "retorno/saves.json").read_bytes())
        for i, key in enumerate(labels):
            y = 44 + 62 * i
            draw.text((x, y + 20), key, fill="white")
            for j, phase in enumerate(("antes", "depois", "retorno")):
                if phase == "retorno":
                    src, view = folder / phase / f"{key}.png", old[key]["first"]
                else:
                    src = folder / phase / f"{key}-interacao.png"
                    view = json.loads((folder / phase / "data.json").read_bytes())["cases"][key]["visits"]["interacao"]
                u, v = [a - b for a, b in zip(view["xy"], view["player"])]
                cx, cy = 120 + 16 * u, 72 + 16 * v
                with Image.open(src) as camera:
                    table.paste(camera.crop((cx - 32, cy - 24, cx + 32, cy + 32)), (x + 52 + 71 * j, y))
    table.save(dest / "comparacao.png")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("dest", type=Path)
    a = p.parse_args()
    panel(a.root, a.dest)
