"""Confere a retomada na v12 do #205."""

from conferir_crise import package
from retorno import ROOT, verify

if __name__ == "__main__":
    package(verify, ROOT / "retorno", ["pos-jogo-continue"])
