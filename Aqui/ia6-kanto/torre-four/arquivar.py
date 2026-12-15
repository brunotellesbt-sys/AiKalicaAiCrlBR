"""Archive field observations and original screenshots, never ROMs or batteries."""

from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
GALLERY = (
    "torre-leste/antes",
    "torre-leste/atualizado",
    "torre-leste/encontro",
    "torre-sul/mapa-35-89",
    "torre-sul/encontro",
    "legado-surf/praia",
    "legado-surf/atualizado",
    "atual-surf/fala",
    "atual-casa/mapa-37-15",
    "perfis/02-2/nativas/nome-ilha",
)


def archive(field, profiles, phases, door, water, legacy, ed):
    files = {
        "silph/fases.json": phases / f"{ed}.json",
        "agua/retomadas.json": water / "resumo.json",
        "agua/legado.json": legacy / ed / "legado.json",
    }
    for prefix, directory in [("", field / ed), ("perfis/", profiles / ed), ("silph/", door / ed)]:
        for item in directory.rglob("*"):
            if item.suffix in (".json", ".png"):
                if "falha" in item.name:
                    raise ValueError(item)
                files[prefix + item.relative_to(directory).as_posix()] = item
    if sum(k.endswith("/resultado.json") for k in files) != 16:
        raise ValueError(f"Faltam registros de campo em {ed}")
    (HERE / ed).mkdir(exist_ok=True)
    for key in GALLERY:
        (HERE / ed / (key.replace("/", "-") + ".png")).write_bytes(files[key + ".png"].read_bytes())
    with ZipFile(HERE / (ed + ".zip"), "w") as out:
        for name, item in sorted(files.items()):
            out.writestr(ZipInfo(name), item.read_bytes(), compress_type=ZIP_DEFLATED)
    print(ed, len(files), "arquivos")


if __name__ == "__main__":
    for edition in ("Normal", "Hard"):
        archive(*(Path(path) for path in sys.argv[1:]), edition)
