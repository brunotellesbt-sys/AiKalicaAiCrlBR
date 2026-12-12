"""Continue the 18 #204 batteries on the distributed v12 and its rod patch."""

import argparse
import ctypes
import json
from pathlib import Path
from zipfile import ZipFile

from testar_varas import (
    DEX,
    HERE,
    PACK,
    PAIRS,
    Services,
    apply,
    digest,
    inventory,
    receipts,
    session,
    visit,
)


def check(core, ed, source, work, z):
    record = json.loads((HERE / f"{ed}.json").read_bytes())
    p = PACK / "v12"
    manifest = json.loads((p / "manifest.json").read_bytes())[ed]
    patch = p / f"{ed}.bps"
    assert digest(source) == manifest["parent_sha256"]
    assert digest(patch) == manifest["bps_sha256"]
    assert patch.read_bytes()[:-12] == (PACK / patch.name).read_bytes()[:-12]
    rom = work / "candidata.gba"
    rom.write_bytes(apply(patch.read_bytes(), source.read_bytes()))
    assert digest(rom) == manifest["rom_sha256"]
    report = dict(**manifest, entregas=[], capturas=[])
    seed = work / "origem.sav"
    for row in record["depois"]:
        first, second = row["primeiro"], row["segundo"]
        item, other = next((n, d) for n, pair in PAIRS.items() for d in pair if d.name == second)
        seed.write_bytes(z.read(f"{ed}/{first}.sav"))
        assert digest(seed) == row["save"]
        trial = dict(origem=first, destino=second)
        for label, path in (("v12", source), ("corrigida", rom)):
            with session(core, path, seed, work) as run:
                assert inventory(run, item) == (1, 0) and receipts(run, item) == [first]
                visit(run, other)
                qty = 2 if label == "v12" and item != 710 else 1
                assert inventory(run, item) == (qty, 0)
                trial[label] = qty
                if label == "corrigida":
                    assert receipts(run, item) == [first]
                    trial["save"] = Services(run).save_and_continue(work / f"{first}.sav")
                    assert inventory(run, item) == (1, 0) and receipts(run, item) == [first]
        report["entregas"].append(trial)
    for row in record["pesca"]:
        item = row["vara"]
        seed.write_bytes(z.read(f"{ed}/pesca-{item}.sav"))
        assert digest(seed) == row["save"]
        with session(core, rom, seed, work) as run:
            assert Services(run).native(DEX, row["especie"], 1)
            assert list(run.position()) == row["margem"] and inventory(run, item) == (1, 0)
            assert run.c.read16(run.c.read32(0x030052CC) + 0x496) == item
            report["capturas"].append(dict(vara=item, especie=row["especie"], origem=digest(seed)))
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("core", type=Path)
    parser.add_argument("ed", choices=["Normal", "Hard"])
    parser.add_argument("source", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    core = ctypes.CDLL(str(args.core.resolve()))
    core.image.restype = ctypes.c_void_p
    work = args.out / args.ed
    work.mkdir(exist_ok=True, parents=True)
    with ZipFile(HERE / "saves.zip") as z:
        result = check(core, args.ed, args.source, work, z)
    (args.out / f"{args.ed}.json").write_text(json.dumps(result, indent=2) + "\n")
    print(args.ed, "· 6 entregas e 3 capturas retomadas")


if __name__ == "__main__":
    main()
