"""Organiza imagens e baterias dos ensaios concluídos. Não inclui ROMs."""

from pathlib import Path
import json
from shutil import copyfile
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PAIR = json.loads((ROOT / "mods/hoenn/gen1-4-costa-234/manifest.json").read_bytes())


def pack(root, dest, groups):
    with ZipFile(HERE / dest, "w") as out:
        for group in groups:
            paths = sorted(p for p in (root / group).rglob("*") if p.is_file())
            if not paths:
                raise ValueError(group)
            for path in paths:
                if path.suffix not in (".sav", ".png", ".json") or "erro" in path.name:
                    raise ValueError(path)
                info = ZipInfo(str(path.relative_to(root)))
                out.writestr(
                    info, path.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9
                )


def gallery(run):
    for ed, entry in PAIR.items():
        src = run / "costa" / ed
        dst = HERE / ed
        dst.mkdir(exist_ok=True)
        for tag in ("06", "06-mar", "07", "08", "09", "telhado", "leste", "sul"):
            trial = json.loads((src / (tag + ".json")).read_bytes())
            if trial["depois"]["rom"] != entry["rom_sha256"]:
                raise ValueError(tag)
            for old, new in (("base-continue", "antes"), ("atual", "depois")):
                copyfile(src / f"{tag}-{old}.png", dst / f"{tag}-{new}.png")
        for name in (
            "07-item",
            "06-barco",
            "08-oeste",
            "08-norte",
            "09-casa",
            "ginasio",
        ):
            copyfile(src / (name + ".png"), dst / (name + ".png"))
        for name in ("surf-apoio", "pe-apoio"):
            copyfile(
                run / "portos" / ed / "JourneyCinnabarSailorsLodge" / (name + ".png"),
                dst / (name + ".png"),
            )
    pack(run / "costa", "campo.zip", PAIR)


if __name__ == "__main__":
    run = Path(sys.argv[1])
    gallery(run)
    if "--campo" not in sys.argv:
        pack(
            run,
            "regressoes.zip",
            ("pe", "portos", "retomadas", "travessias", "ginasios", "legado", "lua"),
        )
