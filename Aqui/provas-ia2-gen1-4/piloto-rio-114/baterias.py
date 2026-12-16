"""Reabre os 24 saves da IA 3, preserva o percurso do mar e confere a nova saída."""

from pathlib import Path
from tempfile import TemporaryDirectory
import json, sys
from ensaio import PILOT
import retomar
from travessias import SEA, Voyage, grid_word


class Ligacao(Voyage):
    def bump(self, key, label):
        # O controle do #253 esperava um recife. A mesma cena agora precisa de água.
        assert (key, label) == (16, "recife")
        self.observe(SEA)
        assert self.coast.step(SEA, "R") == (*SEA[:2], 7, 17)
        assert grid_word(self.c, 7, 17) == grid_word(self.c, 8, 17) == 0x1170
        self.snap("saida-livre")


def check(lib, roms, out):
    source = json.loads(
        (Path(__file__).parent.parent / "recuo/rota114.json").read_text()
    )
    for ed, row in source.items():
        row["rom_sha256"] = PILOT[ed]
    with TemporaryDirectory() as work:
        manifest = Path(work) / "pares.json"
        manifest.write_text(json.dumps(source, indent=2) + "\n")
        original = retomar.Voyage
        try:
            retomar.Voyage = Ligacao
            retomar.main(lib, roms, manifest, out)
        finally:
            retomar.Voyage = original


if __name__ == "__main__":
    check(*sys.argv[1:])
