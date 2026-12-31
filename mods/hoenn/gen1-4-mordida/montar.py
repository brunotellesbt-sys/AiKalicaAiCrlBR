"""Mordida na terceira tentativa válida e evoluções fixas nas duas edições."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-inicio-cinnabar/manifest.json"
transform = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))["transform"]


def install(data, edition):
    return transform(data, edition, False, HERE)


def parent(data, edition):
    return transform(data, edition, True, HERE)


# Saída de sh compilar.sh. A instalação do BPS dispensa binutils.
CODE = bytes.fromhex(
    "0120704710b500f08bfb222800d22220084a1268084bd2180021b04208d21388"
    "f22b04d0f121f12b02d1013100e06420118010bdcc52000334220000"
)
call = run_path(str(HERE.parent / "gen1-4-foz/hooks.py"))["call"]
PATCHES = (
    (0x153164, "06a0d4702abd1514f925f9fa283fd9758f64ae038e0bef6ce9f937bdc9e90305",
     call(0x1795A0, 0x153164)),
    (0x17959C, "98212629b78aa8fa139fd100363494579d878f64f2dc81b4281edbc8d727be93",
     CODE.ljust(64, b"\0")),
    # lock, faceplayer, goto do tutor de Dragon Ascent, sem gravar a região.
    (0x3F0549, "acc9cfaaf332809f58c4c46a410710ce39d303a7f5eb67472268f295329b2691",
     (bytes.fromhex("6a 5a 05") + pack("<I", 0x083F0575)).ljust(44, b"\0")),
    (0x3F05AF, "f8a2959f890bf33829534c3ea14c2023e33aee2f3c299677f6cd9f0258d1f7d5",
     b"\xff" * 194),
)


def adjust(original):
    data = bytearray(original)
    for offset, expected, change in PATCHES:
        area = slice(offset, offset + len(change))
        if sha256(data[area]).hexdigest() != expected:
            raise ValueError(f"Trecho inesperado em {offset:#x}")
        data[area] = change
    return bytes(data)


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
            raise ValueError(f"Base de {edition} divergente do #399")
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
