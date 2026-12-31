"""Gerar os pares de #319 somente com as capturas originais das provas."""
from pathlib import Path
from subprocess import run
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DOC = ROOT / "docs/design/familias-385"


def render(folder, name, *pairs):
    args = [sys.executable, ROOT / "tools/antes_depois.py", DOC / f"{name}.png"]
    for left, right in pairs:
        args.extend(["--par", folder / left, folder / right])
    run(args, check=True)


def main():
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for path in HERE.glob("*.zip"):
            with ZipFile(path) as z:
                for p in z.namelist():
                    if p.endswith(".png"):
                        z.extract(p, folder / path.stem)
        for name, rows in {
            "eevee": ("Normal/sylveon", "Hard/espeon", "Normal/umbreon"),
            "nivel": ("Hard/sirfetchd", "Normal/ursaluna"),
            "golpes": ("Normal/wyrdeer", "Hard/annihilape"),
            "formas": ("Hard/dudunsparce", "Normal/cursola", "Hard/clodsire"),
            "surf": ("Normal/rota-111", "Hard/labirinto"),
        }.items():
            suffix = "encontro" if name == "surf" else "depois"
            paths = [("campo-" if name == "surf" else "") + f"{row}/{suffix}.png" for row in rows]
            render(folder, name, *((f"base-{p}", p) for p in paths))

        # Pares complementares da mesma versão, identificados à parte no guia.
        render(HERE / "resumos", "segmentos", *((f"dudunsparce-{ed}.png", f"tres-segmentos-{ed}.png")
                                               for ed in ("Normal", "Hard")))
        render(folder, "aprendizado", *((f"completos-{p}/golpe-1.png", f"completos-{p}/golpe-2.png")
                                       for p in ("Normal/wyrdeer", "Hard/annihilape")))
        render(folder, "capturas", *((f"campo-{p}/encontro.png", f"campo-{p}/depois.png")
                                    for p in ("Normal/rota-111", "Hard/labirinto", "Normal/seafoam")))


if __name__ == "__main__":
    main()
