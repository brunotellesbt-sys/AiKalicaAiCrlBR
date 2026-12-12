"""Carry a #188 loss through a real #191 save, then apply the incremental BPS."""

import argparse
import ctypes
import json
from pathlib import Path
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile

from bilhetes import FIELD, HERE, PACK, Run, Services, apply, collect, digest, gift_state
from recuperar import ISSUED, LOST


def migrate(c, ed, current, folder, output):
    meta = json.loads((PACK / "recuperacao.json").read_bytes())[ed]
    release = PACK.parent / "gen1-4-birth-island" / f"{ed}-integracao.json"
    baseline = json.loads(release.read_bytes())
    delta = PACK / f"{ed}-apos-191.bps"
    assert digest(current) == baseline["rom_sha256"] == meta["birth_sha256"]
    assert digest(delta) == meta["delta_sha256"]
    candidate = folder / "nova.gba"
    candidate.write_bytes(apply(delta.read_bytes(), current.read_bytes()))
    assert digest(candidate) == meta["rom_sha256"]
    record = json.loads((HERE / f"recuperacao-{ed}.json").read_bytes())
    seed = folder / "perda.sav"
    with ZipFile(HERE / f"recuperacao-{ed}.zip") as z:
        seed.write_bytes(z.read(f"{ed}/perda.sav"))
    assert digest(seed) == record["perda"]["falha"]["save_apos_falha"]
    result = dict(origem=digest(current), candidata=digest(candidate), perda=digest(seed))
    assert baseline["oldale"]["consumido_sem_item"]["final"] == LOST
    with ZipFile(output.with_suffix(".zip"), "w", compression=ZIP_DEFLATED) as z:
        for label, cartridge, expected in (("apos-191", current, LOST), ("reposicao", candidate, ISSUED)):
            try:
                run = Run(c, cartridge, seed, folder, FIELD)
                assert gift_state(run) == LOST and 4 in run.visible()
                assert not collect(run) and gift_state(run) == expected
                seed = folder / f"{label}.sav"
                saved = Services(run).save_and_continue(seed)
                assert gift_state(run) == expected
                if 4 in run.visible():
                    assert not collect(run) and gift_state(run) == expected
                result[label] = dict(save=saved, estado=gift_state(run))
                z.write(seed, f"{ed}/{seed.name}")
            finally:
                c.stop()
    output.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute sem -O para manter os testes ativos")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=["Normal", "Hard"])
    for key in ("current", "bridge", "output"):
        p.add_argument(key, type=Path)
    args = p.parse_args()
    core = ctypes.CDLL(str(args.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    with tempfile.TemporaryDirectory() as tmp:
        migrate(core, args.edition, args.current, Path(tmp), args.output)
