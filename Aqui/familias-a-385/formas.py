"""Abrir o resumo de cada Dudunsparce a partir da bateria salva pela prova de quatro golpes."""
import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from completos import FULL
from jogar_evolucoes import Bag, FIELD, PARTY_INPUT, ROOT, Rescue, snapshot


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edicao", choices=("Normal", "Hard"))
    parser.add_argument("ponte", type=Path)
    parser.add_argument("saida", type=Path)
    args = parser.parse_args()
    ed = args.edicao
    lib = ctypes.CDLL(str(args.ponte.resolve()))
    lib.read32.restype = ctypes.c_uint32
    lib.image.restype = ctypes.c_void_p
    rom = ROOT / f"roms/Pokemon-Journey-Gen1-4-{ed}.gba"
    args.saida.mkdir(parents=True, exist_ok=True)
    with ZipFile(Path(__file__).with_name(f"completos-{ed}.zip")) as z:
        for name in ("dudunsparce", "tres-segmentos"):
            log = json.loads(z.read(f"{name}/resultado.json"))
            assert sha256(rom.read_bytes()).hexdigest() == log["rom"]
            with TemporaryDirectory() as tmp:
                path = Path(tmp) / "inicio.sav"
                path.write_bytes(z.read(f"{name}/final.sav"))
                g = Rescue(lib, rom, path, Path(tmp), FIELD)
                g.inputs, g.steps, g.meta, g.output = [], [], {}, args.saida
                try:
                    b = Bag(g)
                    assert snapshot(b) == log["retorno"]
                    assert log["retorno"]["equipe"][0]["especie"] == FULL[name].target
                    b.key(8)
                    actions = [lib.read8(0x0203AEA0 + i) for i in range(lib.read8(0x0203AEAE))]
                    delta = actions.index(1) - lib.read8(0x0203AE9C)
                    b.key(128 if delta > 0 else 64, abs(delta))
                    b.key(1)
                    g.press(0, 80, 0)
                    assert b.task(PARTY_INPUT)
                    g.press(1, wait=50)
                    g.press(1, wait=120)
                    g.photo(f"{name}-{ed}")
                finally:
                    lib.stop()


if __name__ == "__main__":
    main()
