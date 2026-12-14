"""Confere a tabela da campanha, as 493 contagens em mGBA e as páginas dos peixes."""
import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Aqui/ia5-camaras-e-treino/area"))
from verificar import AREA, ENTRY, FISH, FIELD, Run, Services, locations, visit


def audit(args):
    ed = args.ed
    data = args.rom.read_bytes()
    old = (args.games / f"Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes()
    before = list(ENTRY.iter_unpack(old[AREA]))
    after = list(ENTRY.iter_unpack(data[AREA]))
    changes = [(a, b) for a, b in zip(before, after, strict=True) if a != b]
    assert len(before) == 2539
    assert [new[0] for old, new in changes] == [488, 491, 492, 456, 457]
    assert sha256(data[AREA]).hexdigest() == "14d89b830aff3b12924729e976114e67e828d252254c3c03cff704cef2f4f5e9"
    rows = locations(data[AREA])
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    c = ctypes.CDLL(str(args.bridge.resolve()))
    c.image.restype = ctypes.c_void_p
    with TemporaryDirectory() as temp:
        folder = Path(temp)
        game = Run(c, args.rom.resolve(), seed, folder, FIELD)
        try:
            svc = Services(game)
            counts = [svc.native(0x0817A0F8, n) for n in range(1, 494)]
            assert sum(counts) == 977 and counts == list(map(len, rows.values()))
            assert [n for n, count in enumerate(counts, 1) if count > 32] == list(FISH)
            assert [n for n, count in enumerate(counts, 1) if not count] == [489]
            assert counts[455:457] == [131, 131]
            print(ed, len(counts), sum(counts), flush=True)
        finally:
            c.stop()
        checks = {}
        for n in (*FISH, 488, 491, 492, 489, 320, 321):
            case = visit(c, args.rom.resolve(), seed, folder, n, rows[n], "lunar", folder)
            if n in FISH:
                assert case["paginas"] == [32, 32, 32, 32, 3] and case["passos_zoom"] == 262
                assert rows[n][-1] == (0x6006, 99, 35)
            checks[n] = case
            print(ed, n, case["paginas"], flush=True)
    return dict(rom=sha256(data).hexdigest(), area=sha256(data[AREA]).hexdigest(),
                mudancas=changes, contagens=counts, menus=checks)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python sem -O")
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("rom", "bridge", "out", "games"):
        parser.add_argument(key, type=Path)
    parser.add_argument("ed", choices=("Normal", "Hard"))
    args = parser.parse_args()
    (args.out / f"area-{args.ed}.json").write_text(json.dumps(audit(args), indent=2) + "\n")
