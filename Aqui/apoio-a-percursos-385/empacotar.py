"""Arquiva somente os arquivos referenciados por uma execução concluída."""
from argparse import ArgumentParser
from csv import DictReader
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent


def package(source, edition, dest):
    with (HERE / "percursos.tsv").open() as table:
        cases = [row["caso"] for row in DictReader(table, delimiter="\t")]
    with ZipFile(dest, "w") as archive:
        for case in cases:
            folder = source / edition / case
            raw = (folder / "resultado.json").read_bytes()
            data = json.loads(raw)
            if (data["edicao"], data["caso"]) != (edition, case):
                raise ValueError(folder)
            extra = data["detalhes"]
            files = dict(data["baterias"])
            if "save" in extra:
                files[extra["save"]["arquivo"]] = extra["save"]["save_sha256"]
            for point in extra.get("pontos", []) + data["registros"]:
                files[point["arquivo"]] = None
            archive.writestr(ZipInfo(f"{case}/resultado.json"), raw, ZIP_DEFLATED)
            for name, checksum in sorted(files.items()):
                if Path(name).name != name:
                    raise ValueError(name)
                content = (folder / name).read_bytes()
                if checksum and sha256(content).hexdigest() != checksum:
                    raise ValueError(folder / name)
                archive.writestr(ZipInfo(f"{case}/{name}"), content, ZIP_DEFLATED)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("dest", type=Path)
    args = parser.parse_args()
    args.dest.mkdir(exist_ok=True, parents=True)
    for ed in ("Normal", "Hard"):
        package(args.source, ed, args.dest / f"{ed}.zip")
