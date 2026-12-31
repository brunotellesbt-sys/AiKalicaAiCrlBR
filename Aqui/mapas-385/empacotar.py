"""Juntar o resultado das portas aos sete percursos de compatibilidade."""

import sys
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent


def package(work, edition):
    old = work / "legado" / edition
    files = {
        "portas.json": work / f"portas-{edition}.json",
        "condicoes.json": work / f"condicoes-{edition}.json",
        "legado/resultado.json": old / "resultado.json",
    }
    for suffix in ("*.png", "*.sav"):
        for file in sorted(old.glob(suffix)):
            files["legado/" + file.name] = file
    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        for name, file in files.items():
            archive.writestr(ZipInfo(name), file.read_bytes(), ZIP_DEFLATED, compresslevel=9)
    (HERE / f"{edition}.zip").write_bytes(buffer.getvalue())


if __name__ == "__main__":
    package(Path(sys.argv[1]), sys.argv[2])
