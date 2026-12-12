"""Exercise the paged campaign AREA on actual v12 terrain."""

import argparse
import ctypes
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TESTS = ROOT / "Aqui/ia5-camaras-e-treino/area"
sys.path.insert(0, str(TESTS))
from verificar import AREA, FISH, CONTROLS, census, digest, future_table, locations, visit


def test(core, edition, parent, rom, folder):
    meta = json.loads((HERE / "manifest.json").read_bytes())[edition]
    data = rom.read_bytes()
    assert digest(data) == meta["rom_sha256"] and digest(parent.read_bytes()) == meta["parent_sha256"]
    assert data[AREA] == future_table(edition, parent.read_bytes()[AREA])
    rows = locations(data[AREA])
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{edition.lower()}-24-insignias.sav"
    baseline = json.loads((TESTS / f"{edition}.json").read_bytes())
    counts = census(core, rom, seed, folder, rows)
    assert counts == baseline["campanha"]["contagem"]
    checks = {}
    for n in FISH + CONTROLS:
        case = visit(core, rom, seed, folder, n, rows[n], "v12", folder)
        assert case["rodapes"] == baseline["campanha"]["entradas"][str(n)]["rodapes"]
        if n in FISH:
            assert rows[n][98] == (24417, 178, 99)
            assert case["paginas"] == [32, 32, 32, 32, 2] and case["passos_zoom"] == 260
            case["registro_99"] = rows[n][98]
        checks[n] = case
        print(edition, n, case["paginas"], flush=True)
    return dict(rom_sha256=digest(data), especies=len(counts), total=sum(counts), entradas=checks)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parents", "games", "bridge", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    core = ctypes.CDLL(str(args.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    proof = {}
    for ed in ("Normal", "Hard"):
        with TemporaryDirectory() as temp:
            file = f"Pokemon-Journey-Gen1-4-{ed}.gba"
            proof[ed] = test(core, ed, args.parents / file, args.games / file, Path(temp))
    args.output.write_text(json.dumps(proof, indent=2) + "\n")
