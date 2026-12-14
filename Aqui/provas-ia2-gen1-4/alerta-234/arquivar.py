"""Empacota os arquivos nativos e seleciona quadros sem alterar as imagens."""

from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import sys
import json
from hashlib import sha256

HERE = Path(__file__).resolve().parent
GALLERY = (
    "03-antes",
    "03-depois",
    "03-sul-antes",
    "03-sul-depois",
    "05-surf-antes",
    "05-surf-depois",
    "05-pe-depois",
    "12-antes",
    "12-depois",
    "12-copas",
    "agua-15-8-9-antes",
    "antigo-15-mar",
    "agua-18-19-20-antes",
    "antigo-18-mar",
    "elixir",
    "agua-18-19-volta",
)


def collect(work, output):
    output.mkdir(exist_ok=True, parents=True)
    with ZipFile(
        output / "provas.zip", "w", compression=ZIP_DEFLATED, compresslevel=9
    ) as z:
        for ed in ("Normal", "Hard"):
            folder = work / "campo" / ed
            sha = json.loads((folder / "campo.json").read_bytes())["pedras"]["rom"]
            for section in (
                "campo",
                "divisas",
                "legacy",
                "desembarque",
                "agua-final",
                "margens-final",
                "habs",
            ):
                src = work / section / ed
                if section == "habs":
                    src = src / "campo"
                target = "habitats" if section == "habs" else section
                if not src.is_dir():
                    raise ValueError(src)
                for path in sorted(src.rglob("*")):
                    if not path.is_file():
                        continue
                    if path.suffix == ".json":
                        data = json.loads(path.read_bytes())
                        if data.get("rom", sha) != sha:
                            raise ValueError(f"ROM divergente em {path}")
                    z.write(path, f"{ed}/{target}/{path.relative_to(src)}")
            photos = output / ed
            photos.mkdir(exist_ok=True)
            for frame in GALLERY:
                name = frame + ".png"
                (photos / name).write_bytes((folder / name).read_bytes())
            for before in ("antes", "depois"):
                for name in ("37-0", "0-30", "37-56"):
                    raw = (folder / before / (name + ".png")).read_bytes()
                    (photos / f"{name}-{before}.png").write_bytes(raw)
    # Os arquivos auxiliares e os percursos completos ficam no ZIP.
    print(sha256((output / "provas.zip").read_bytes()).hexdigest())


if __name__ == "__main__":
    collect(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else HERE)
