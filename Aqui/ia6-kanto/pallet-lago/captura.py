"""Valida o encontro no canal que continua navegável após a reforma."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "ia5-camaras-e-treino/habitats-234"))
from divisas_248 import Trip, Run, FIELD, bridge, game
from costa import PALLET, LANES


def main(lib, edition, dest):
    lane = LANES["Pallet"]._replace(
        start=(PALLET + 39, 10, 0, 8), entry=(PALLET, 10, 29, 8),
        approach="", search="UUUUUU",
    )
    core = bridge(lib)
    rom, seed = game(edition)
    dest.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as work:
        run = Run(core, rom, seed, Path(work), FIELD)
        try:
            record = Trip(run, dest).travel(lane, rom, seed)
            (dest / "viagem.json").write_text(json.dumps(record, indent=1)+"\n")
            print(edition, record["especie"], record["batalha"], record["ida"])
        finally:
            core.stop()


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]))
