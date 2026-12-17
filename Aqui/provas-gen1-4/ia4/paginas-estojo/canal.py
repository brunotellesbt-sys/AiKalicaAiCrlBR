"""Testa o cartão no trecho editado do canal, sem deslocar o jogador."""

import ctypes
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(HERE.parent / p) for p in ("estojo-alinhado", "estojo")]
from gravar import FULL, masks, visit
sys.path.insert(0, str(ROOT / "tools/hoenn"))
from gen1_4_downloads import rom_at_layer
from validar import Run, capture

ARCHIVE = HERE.parents[1] / "ia3/rota114/divisas/antes.zip"
SEED = "oeste/107-00"
STEPS = [
    (key, (i * delta) % 3)
    for key, delta in ((256, 1), (512, -1), (4, 1))
    for i in (1, 2, 3)
]


def check_position(run):
    assert run.location() == (96, 8) and run.position() == (2, 30)
    assert run.unlocked() and masks(run) == FULL


def record(core, folder, ed):
    rom_data = rom_at_layer(ROOT, ed, "gen1-4-paginas-estojo")
    manifest = ROOT / "mods/hoenn/gen1-4-paginas-estojo/manifest.json"
    digest = sha256(rom_data).hexdigest()
    assert digest == json.loads(manifest.read_bytes())[ed]["rom_sha256"]
    with ZipFile(ARCHIVE) as z:
        seed = json.loads(z.read(f"{ed}/{SEED}/registro.json"))
        key = seed["files"]["local.sav"]
        data = z.read("blobs/" + key)
        assert sha256(data).hexdigest() == key
        assert seed["saves"]["local"][:5] == [96, 8, 2, 30, 8]
    folder.mkdir(parents=True, exist_ok=False)
    row = {"rom": digest, "origem": key, "posicao": [96, 8, 2, 30]}
    with TemporaryDirectory() as name:
        tmp = Path(name)
        rom = tmp / "cartao-266.gba"
        rom.write_bytes(rom_data)
        src = tmp / "canal.sav"
        src.write_bytes(data)
        game = Run(core, rom, src, tmp, 0x081A7A31)
        try:
            for label in ("entrada", "continue"):
                check_position(game)
                game.press(0, wait=210)
                capture(core).save(folder / f"{label}.png")
                row[label] = visit(game, folder, label, STEPS, check_position)
                if label == "entrada":
                    row["save"] = game.save_continue(folder / "canal.sav")
            assert row["entrada"] == row["continue"]
        finally:
            core.stop()
    (folder / "registro.json").write_text(json.dumps(row, indent=2) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Execute sem -O")
    core = ctypes.CDLL(str(Path(sys.argv[1]).resolve()))
    core.image.restype = ctypes.c_void_p
    for edition in ("Normal", "Hard"):
        record(core, Path(sys.argv[2]) / edition, edition)
        print(edition, "OK", flush=True)
