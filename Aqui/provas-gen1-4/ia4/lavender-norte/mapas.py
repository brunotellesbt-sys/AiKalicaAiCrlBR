"""Repete os 166 percursos de cada edição e confronta a planilha de atribuições."""

from pathlib import Path
import csv
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE.parent / "mapas"))
import portas
import circuitos
import condicoes
import passagens
import resumir


def main():
    if not __debug__:
        raise ValueError("Execute sem -O")
    roms, lib, dest, *editions = sys.argv[1:]
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    ref = ROOT / "mods/hoenn/gen1-4-lavender-norte/manifest.json"
    for ed, row in json.loads(ref.read_bytes()).items():
        portas.ROMS[ed] = row["rom_sha256"]
    # Only redirect the summary reader. Keep the original map index and saves.
    resumir.HERE = dest
    editions = editions or list(portas.ROMS)
    for ed in editions:
        name = Path(roms) / f"Pokemon-Journey-Gen1-4-{ed}.gba"
        for module, prefix in [
            (portas, ""),
            (condicoes, "condicoes-"),
            (passagens, "passagens-"),
            (circuitos, "lost-"),
            (circuitos, "dotted-"),
        ]:
            sys.argv = [
                module.__file__,
                ed,
                str(name),
                lib,
                str(dest / f"{prefix}{ed}.json"),
            ]
            if module is circuitos:
                sys.argv.extend(["--circuit", prefix[:-1]])
            module.main()
        with (ROOT / "Aqui/redistribuicao-mapas-gen1-4.tsv").open() as f:
            ids = {
                r["map_id"]
                for r in csv.DictReader(f, delimiter="\t")
                if r["responsavel_atual"] == "IA 4"
            }
        result = resumir.evidence(ed)
        assert len(ids) == 166 and set(result) == ids, ids.symmetric_difference(result)
        print(ed, len(result), "OK", flush=True)


if __name__ == "__main__":
    main()
