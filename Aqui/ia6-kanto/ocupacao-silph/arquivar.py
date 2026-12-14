"""Archive only the JSON observations and original PNGs, never a ROM or a battery."""

from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
GALLERY = (
    "legado/rua-base",
    "antes/area-1",
    "durante/area-1",
    "depois/area-1",
    "legado/recepcao",
    "legado/cartao-migrado",
    "predio/mapa-37-10",
    "predio/mapa-35-47",
    "missao/rival-7f",
    "missao/cartao",
    "missao/vitoria-continue",
    "alianca/alianca-continue",
)


def archive(folder, negative, ed):
    (HERE / ed).mkdir(exist_ok=True)
    for key in GALLERY:
        source = folder / ed / (key + ".png")
        (HERE / ed / (key.replace("/", "-") + ".png")).write_bytes(source.read_bytes())
    files = {
        "base.json": negative / (ed + ".json"),
        "fases.json": folder / "fases" / (ed + ".json"),
    }
    for prefix, directory in [
        ("", folder / ed),
        ("entrada/", folder / "porta" / ed),
        ("anterior/", folder / "anterior" / ed),
    ]:
        for item in directory.rglob("*"):
            if item.suffix in (".json", ".png"):
                assert "falha" not in item.name
                files[prefix + item.relative_to(directory).as_posix()] = item
    with ZipFile(HERE / (ed + ".zip"), "w") as out:
        for name, item in sorted(files.items()):
            out.writestr(ZipInfo(name), item.read_bytes(), compress_type=ZIP_DEFLATED)
    print(ed, len(files), "files")


if __name__ == "__main__":
    for edition in ("Normal", "Hard"):
        archive(Path(sys.argv[1]), Path(sys.argv[2]), edition)
