"""Ampliar a janela de resposta e fisgar com um único toque por mordida."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-retorno-mirage/manifest.json"
transform = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))["transform"]


def install(data, edition):
    return transform(data, edition, False, HERE)


def parent(data, edition):
    return transform(data, edition, True, HERE)


def adjust(data):
    # Fishing_WaitForA incrementa e testa o limite antes de consultar newKeys.
    limit = 120 + 1
    rom = bytearray(data)
    for offset, old, new in (
        (0x153088, b"\x1e\x23", bytes([limit, 0x23])),  # Super Rod
        (0x1530C4, pack("<HH", 36, 33), pack("<HH", limit, limit)),  # Old / Good
        # Só o ramo de sucesso passa direto a Fishing_MonOnHook (estado 11).
        (0x1530BC, b"\x0a\x23", b"\x0b\x23"),
    ):
        if rom[offset:offset + len(old)] != old:
            raise ValueError(f"Rotina de pesca inesperada em {offset:#x}")
        rom[offset:offset + len(old)] = new
    return bytes(rom)


def build(source, output):
    bps = run_path(str(ROOT / "tools/rom_hacks/remove_hm_walls.py"))["bps"]
    apply = run_path(str(ROOT / "tools/unova/bps.py"))["apply"]
    base = json.loads(BASE.read_bytes())
    report = {}
    output.mkdir(parents=True, exist_ok=False)
    patches = output / "montagem"
    patches.mkdir()
    (output / "roms").mkdir()
    for edition in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{edition}.gba"
        original = (source / name).read_bytes()
        digest = sha256(original).hexdigest()
        if digest != base[edition]["rom_sha256"]:
            raise ValueError(f"Base de {edition} divergente do #354")
        final = adjust(original)
        info = dict(parent_sha256=digest, rom_sha256=sha256(final).hexdigest())
        for suffix, a, b in (("", original, final), ("-volta", final, original)):
            key = edition + suffix
            patch = bps(a, b)
            if apply(patch, a) != b:
                raise ValueError(f"BPS inválido em {key}")
            (patches / (key + ".bps")).write_bytes(patch)
            info[key + "_sha256"] = sha256(patch).hexdigest()
        (output / "roms" / name).write_bytes(final)
        report[edition] = info
        print(edition, info["rom_sha256"])
    (patches / "manifest.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]))
