"""Reúne os registros do mGBA e valida a origem das quatro batalhas."""

import argparse
import json
import sys
from pathlib import Path

from check import HERE, TESTS, read, check


def collect(folder, edition):
    sys.path.insert(0, str(TESTS))
    from conferir_lorelei import verify
    meta = read(HERE / "manifest.json")
    setting = ("corrigida", TESTS / "lorelei-publica", "entrada.sav", meta)
    fights = {}
    for order in "AB":
        src = folder / "lorelei" / edition / order / edition
        verify(lambda name: (src / name).read_bytes(), edition, order, setting=setting)
        fights[order] = read(src / order / "resultado.json")
    trials = folder / "provas" / edition
    result = dict(maps=read(folder / f"{edition}.json"), lorelei=fights,
                  routes=[read(file) for file in sorted((trials / "rotas").glob("*.json"))],
                  panoramas=read(trials / "salas/resultado.json"),
                  campaign=read(trials / "campanha/resultado.json"))
    (HERE / "native" / f"{edition}.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    check(edition)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    for ed in ("Normal", "Hard"):
        collect(args.out, ed)
