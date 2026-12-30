import sys
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
apply = run_path(str(HERE.parent / "gen1-4-coast04/editar_altura.py"))["apply"]
if __name__ == "__main__":
    for name, lid in (("MossdeepCity", 7), ("Route127", 43)):
        apply(
            Path(sys.argv[1]).resolve(),
            name,
            lid,
            80,
            name + "_OK 5",
            5,
            source=HERE / "pontas.js",
        )
