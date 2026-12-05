"""Open both recorded endings of one Gen 1–4 edition and verify the original encounters."""
import argparse
import ctypes
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools" / "hoenn"))
sys.path.insert(0, str(ROOT / "mods" / "hoenn" / "porygon-prayer"))
from recover_ia6_avatar_saves import sections
from test_native import Run

# Species, capture flag, chamber, and a walkable tile next to the encounter.
ENCOUNTERS = (
    (483, 0x1B02, 27, 12, 25),
    (484, 0x1B18, 28, 5, 6),
    (487, 0x1AFA, 29, 4, 17),
    (493, 0x1B32, 30, 14, 4),
)
ORDERS = tuple(permutations(range(4)))


def boxed_species(data, offset):
    personality, trainer = struct.unpack_from("<II", data, offset)
    encrypted = struct.unpack_from("<12I", data, offset + 32)
    decoded = struct.pack("<12I", *(word ^ trainer ^ personality for word in encrypted))
    stored, = struct.unpack_from("<H", data, offset + 28)
    assert stored == sum(struct.unpack("<24H", decoded)) & 0xFFFF
    growth = ORDERS[personality % 24].index(0)
    species, = struct.unpack_from("<H", decoded, growth * 12)
    return species & 0x3FF


def check(core, rom, record, work):
    save = HERE / record["save"]
    data = save.read_bytes()
    assert sha256(data).hexdigest() == record["save_sha256"]
    slots = [sections(data, index) for index in (0, 1)]
    latest = max(slots, key=lambda slot: struct.unpack_from("<I", data, slot[0] + 4092)[0])
    # These four authenticated batteries place the quartet in consecutive PC records.
    for index, (species, *_) in enumerate(ENCOUNTERS):
        assert boxed_species(data, latest[6] + 0x54 + 80 * index) == species
    run = Run(core, rom, save, work, field_callback=0x081A7A31)
    try:
        assert [*run.location(), *run.position()] == record["mapa_e_posicao"]
        assert run.var(0x4083) == 8 and run.var(0x405F) == 1 and run.var(0x40FE) == 7
        assert all(run.flag(start + bit) for start in (0xB5D, 0x1AB0, 0x1040) for bit in range(8))
        party_count = core.read8(core.read32(0x030052CC) + 0x234)
        assert party_count == 6
        for _, flag, chamber, x, y in ENCOUNTERS:
            assert run.flag(flag)
            run.warp((97, chamber), x, y)
            assert 1 not in run.visible()
    finally:
        core.stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("library", type=Path)
    parser.add_argument("rom", type=Path)
    args = parser.parse_args()
    rom = args.rom.resolve()
    digest = sha256(rom.read_bytes()).hexdigest()
    manifest = json.loads((ROOT / "mods/hoenn/gen1-4-joint/validation.json").read_bytes())
    edition = next((e for e, row in manifest["editions"].items() if row["rom_sha256"] == digest), None)
    if edition is None:
        parser.error("Use a candidata Gen 1–4 Normal ou Hard do PR #156.")
    cases = json.loads((HERE / "resultados.json").read_bytes())[edition]["percursos"]
    core = ctypes.CDLL(str(args.library.resolve()))
    core.image.restype = ctypes.c_void_p
    for name, record in cases.items():
        with TemporaryDirectory() as tmp:
            check(core, rom, record, Path(tmp))
        print(edition, name, "OK")


if __name__ == "__main__":
    main()
