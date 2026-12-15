"""Check fresh #250 field runs with this pair and export a small receipt."""

from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "Aqui/ia5-camaras-e-treino/habitats-234"))
import conferir_costa as coast


def verify(folder):
    # The historical checker reads the #248 manifest by default. Use the new
    # parent-bound manifest for this process only, retaining all of its checks.
    coast.MANIFEST = ROOT / "mods/hoenn/gen1-4-rival-torre/manifest.json"
    with TemporaryDirectory() as tmp:
        bundle = Path(tmp) / "trips.zip"
        with ZipFile(bundle, "w", ZIP_DEFLATED) as z:
            for ed in coast.EDITIONS:
                for f in sorted((folder / ed).rglob("*")):
                    if f.is_file() and f.suffix in (".sav", ".png", ".json"):
                        z.write(f, f.relative_to(folder))
        coast.verify(bundle, ROOT / "roms")
        coast.negatives(bundle)
        report = {}
        with ZipFile(bundle) as z:
            for ed in coast.EDITIONS:
                area = json.loads(z.read(f"{ed}/area.json"))
                cases = {}
                for key in coast.LANES:
                    row = json.loads(z.read(f"{ed}/{key}/viagem.json"))
                    cases[key] = {
                        "especie": row["especie"],
                        "encontro": row["batalha"],
                        "passos": len(row["passos"]),
                        "duelos": row["duelos"],
                        "save_sha256": sha256(z.read(f"{ed}/{key}/captura.sav")).hexdigest(),
                    }
                report[ed] = {
                    "rom": area["rom"],
                    "area": sorted(map(int, area["menu"])),
                    "fases_sha256": sha256(z.read(f"{ed}/fases.json")).hexdigest(),
                    "viagens": cases,
                }
    (HERE / "costa.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    verify(Path(sys.argv[1]))
