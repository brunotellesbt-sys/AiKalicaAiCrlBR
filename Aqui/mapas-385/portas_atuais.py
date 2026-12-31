"""Repetir a prova local de portas recíprocas da IA 4 nos cinco lotes do #385."""

import csv
import ctypes
import json
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [
    str(ROOT / sub)
    for sub in (
        "tools/porymap",
        "mods/hoenn/gen1-4-fire-emerald",
        "Aqui/provas-gen1-4/ia4/mapas",
    )
]
from campanha import registry
from portas import Cart, audit
from provar import FireRun


def run(lib, edition, dest):
    names = {v: k for k, v in registry()[1].items()}
    source = HERE.parent / "redistribuicao-mapas-gen1-4.tsv"
    with source.open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    rom = ROOT / f"roms/Pokemon-Journey-Gen1-4-{edition}.gba"
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{edition.lower()}-24-insignias.sav"
    data = rom.read_bytes()
    cart = Cart(data)
    core = ctypes.CDLL(str(lib.resolve()))
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    results = []
    with TemporaryDirectory() as name:
        game = FireRun(core, rom, seed, Path(name), 0x081A7A31)
        try:
            for row in rows:
                group, number = names[row["map_id"]]
                result = audit(game, cart, seed, dict(row, group=group, number=number))
                results.append(result)
                if len(results) % 25 == 0:
                    print(
                        edition,
                        len(results),
                        sum(r["status"] == "percurso" for r in results),
                        flush=True,
                    )
        finally:
            core.stop()
    report = dict(
        edicao=edition,
        rom=sha256(data).hexdigest(),
        bateria=sha256(seed.read_bytes()).hexdigest(),
        resultados=results,
    )
    dest.mkdir(parents=True, exist_ok=True)
    (dest / f"portas-{edition}.json").write_text(json.dumps(report, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("As verificações de campo devem estar ativas")
    run(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]))
