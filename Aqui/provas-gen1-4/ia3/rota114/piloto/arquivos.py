"""Pack native evidence by scope. Never include either experimental ROM."""

from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


def archive(group, root, target):
    items = []
    for ed in ("Normal", "Hard"):
        required = {
            "base": [
                f"campo/{ed}/registro.json",
                f"ports/{ed}/registro.json",
                f"replay/{ed}/resumo.json",
                "west.log",
            ],
            "camera": [f"{ed}/{name}/camera.json" for name in ("controle", "foz")],
            "campanha": [f"{ed}/{name}/viagem.json" for name in ("oeste", "volta")],
            "local": [f"{ed}/{name}/000-00/registro.json" for name in ("sem", "com")],
            "panoramas": [f"{ed}/mapas/{code}.png" for code in ("0-29", "0-30", "37-8", "96-7")],
        }[group]
        for name in required:
            if not (root / name).is_file():
                raise ValueError(name)
    for p in sorted(root.rglob("*")):
        if p.is_symlink():
            raise ValueError(p)
        if p.is_file():
            if p.suffix not in (".json", ".png", ".sav") and p != root / "west.log":
                raise ValueError(p)
            items.append(p)
    with ZipFile(target, "x") as z:
        for path in items:
            z.writestr(
                ZipInfo(path.relative_to(root).as_posix()),
                path.read_bytes(),
                compress_type=ZIP_DEFLATED,
                compresslevel=9,
            )


if __name__ == "__main__":
    archive(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]))
