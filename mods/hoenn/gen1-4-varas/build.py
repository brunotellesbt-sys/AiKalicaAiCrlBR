"""Prevent duplicate Old/Super Rods on the two Gen 1–4 campaigns from #202 or #205."""

import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools/hoenn"))
from build_gen1_4_good_rod import EventScripts, RESULT, address, apply, bps, half, sha

# Space after the reef graphics and before harbor-light.
START, LIMIT = 0x1FE7F10, 0x1FE8000
# event, original receipt, item, existing dialogue after delivery
DONORS = {
    "Dewford": (0x2A08DC, 0x101, 709, 0x2A093C),
    "Vermilion": (0x359DA3, 0x1170, 709, 0x359DCB),
    "Mossdeep": (0x2DC523, 0x98, 711, 0x2DC56D),
    "Route12": (0x369D3F, 0x117B, 711, 0x369DB2),
}
PARENT = json.loads((HERE.parent / "gen1-4-area-paginas/manifest.json").read_text())


def transform(source, edition, *, v12=False):
    parent = PARENT
    if v12:
        parent = json.loads((HERE.parent / "gen1-4-surf-v12/manifest.json").read_text())
    if sha(source) != parent[edition]["rom_sha256"]:
        raise ValueError(f"Base diferente da campanha #{205 if v12 else 202} {edition}")
    target = bytearray(source)
    script = EventScripts(START)
    for town, (entry, receipt, rod, already) in DONORS.items():
        original = b"\x6a\x5a\x2b" + half(receipt) + b"\x06\x01" + address(already)
        if source[entry : entry + len(original)] != original:
            raise ValueError(f"Evento inesperado em {town}")
        script.label(town)
        # Keep the donor's own receipt. A missing item with only the other receipt
        # must still be obtainable at this counter, just as on the original ROM.
        script.raw(original)
        for check in (0x47, 0x4A):  # checkitem, checkpcitem
            script.raw(bytes([check]) + half(rod, 1))
            script.eq(RESULT, 1, already)
        script.jump("05", entry + len(original))
        target[entry : entry + 5] = b"\x05" + address(script.labels[town])
    data = script.resolve()
    end = START + len(data)
    if end > LIMIT or source[START:end] != b"\xff" * len(data):
        raise ValueError("Sem espaço para os eventos de pesca")
    target[START:end] = data
    return bytes(target)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("base", type=Path, help="Normal.gba e Hard.gba do #202")
    parser.add_argument("out", type=Path, help="diretório novo para BPS e manifesto")
    parser.add_argument("--v12", action="store_true", help="usar a distribuição do #205 como base")
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    manifest = {}
    for edition in ("Normal", "Hard"):
        source = (args.base / f"{edition}.gba").read_bytes()
        target = transform(source, edition, v12=args.v12)
        patch = bytes(bps(source, target))
        # BPS stores its three CRCs in the last 12 bytes. Keep the #204 edit stream identical.
        if args.v12 and patch[:-12] != (HERE / f"{edition}.bps").read_bytes()[:-12]:
            raise ValueError(f"Alterações diferentes do #204 em {edition}")
        if apply(patch, source) != target:
            raise ValueError(f"Falha na reaplicação de {edition}")
        (args.out / f"{edition}.bps").write_bytes(patch)
        manifest[edition] = dict(parent_sha256=sha(source), rom_sha256=sha(target), bps_sha256=sha(patch))
    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
