"""Read rod quantities, receipts and catches back from the archived batteries."""

from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-varas"
sys.path.insert(0, str(ROOT / "tools/hoenn"))
from recover_ia6_avatar_saves import PAYLOAD, checksum, sections

HOENN = ["Dewford", "Route118", "Mossdeep"]
KANTO = ["Vermilion", "Fuchsia", "Route12"]
FLAGS = dict(zip(HOENN + KANTO, (0x101, 0xE3, 0x98, 0x1170, 0x1173, 0x117B), strict=True))
MAPS = dict(zip(HOENN + KANTO, ((0, 11), (0, 33), (0, 6), (37, 5), (37, 7), (37, 30)), strict=True))


def latest(data):
    assert len(data) == 131072
    slots = [sections(data, s) for s in (0, 1)]
    slot = max(slots, key=lambda s: struct.unpack_from("<I", data, s[0] + 4092)[0])
    for index in range(6):
        start = slot[index]
        assert checksum(data, start) == struct.unpack_from("<H", data, start + 4086)[0]
    key = struct.unpack_from("<H", data, slot[0] + 0xB4)[0]
    block = b"".join(data[slot[i] : slot[i] + PAYLOAD] for i in range(1, 6))
    return key, block


def read(z, ed, name, expected, town, donors):
    data = z.read(f"{ed}/{name}.sav")
    assert sha256(data).hexdigest() == expected
    key, block = latest(data)
    assert tuple(block[4:6]) == MAPS[town]
    rods = sorted(
        (n, q ^ key) for n, q in struct.iter_unpack("<HH", block[0xF10:0x1090]) if n in (709, 710, 711)
    )
    assert rods == sorted((709 + (HOENN + KANTO).index(d) % 3, 1) for d in donors), (ed, name, rods)
    assert {d for d, f in FLAGS.items() if block[0x1E30 + f // 8] & (1 << (f % 8))} == set(donors)
    return block


def verify(z, ed, *, v12=False):
    pack = PACK.parent / "gen1-4-varas-sevii" if v12 else PACK
    here = pack / "native" if v12 else HERE
    source = "gen1-4-surf-v12" if v12 else "gen1-4-area-paginas"
    data = json.loads((here / f"{ed}.json").read_bytes())
    meta = json.loads((pack / "manifest.json").read_bytes())[ed]
    parent = json.loads((PACK.parent / source / "manifest.json").read_bytes())[ed]
    assert meta["parent_sha256"] == parent["rom_sha256"]
    assert sha256((pack / f"{ed}.bps").read_bytes()).hexdigest() == meta["bps_sha256"]
    assert data["edicao"] == ed and meta.items() <= data.items()
    assert data["legado"] == ["pc", "bolsa", "duplicada", "recibo"]
    for i, (a, b, first, other) in enumerate(
        zip(data["antes"], data["depois"], HOENN + KANTO, KANTO + HOENN, strict=True)
    ):
        assert a["primeiro"] == b["primeiro"] == first and a["segundo"] == b["segundo"] == other
        assert a["quantidade"] == (2, 1, 2)[i % 3] and b["quantidade"] == 1
        assert b["recibos"] == [first]
        block = read(z, ed, first, b["save"], first, (HOENN if i < 3 else KANTO)[: i % 3 + 1])
        if v12:
            assert struct.unpack_from("<H", block, 0x2198 + 2 * 0xDC)[0] == 12
    for row, item, town in zip(
        data["pesca"], (709, 710, 711), ("Dewford", "Route118", "Route12"), strict=True
    ):
        assert row["vara"] == item and row["origem"] == town and row["area"]
        assert row["fase"] == (0 if item == 709 else 2) and row["lancamentos"] >= 1
        block = read(z, ed, f"pesca-{item}", row["save"], town, [town])
        if v12:
            assert struct.unpack_from("<H", block, 0x2198 + 2 * 0xDC)[0] == 12
        assert struct.unpack_from("<hh", block) == tuple(row["margem"])
        assert struct.unpack_from("<H", block, 0x496)[0] == item
        dex = row["especie"] - 1
        assert 0 <= dex < 493 and block[0x452D + dex // 8] & (1 << (dex % 8))
    print(f"{ed} · 6 entregas e 3 capturas conferidas nas baterias")


def verify_v12(z, ed):
    data = json.loads((HERE / "v12" / f"{ed}.json").read_bytes())
    meta = json.loads((PACK / "v12/manifest.json").read_bytes())[ed]
    parent = json.loads((PACK.parent / "gen1-4-surf-v12/manifest.json").read_bytes())[ed]
    patch = (PACK / "v12" / f"{ed}.bps").read_bytes()
    assert meta["parent_sha256"] == parent["rom_sha256"] and meta.items() <= data.items()
    assert sha256(patch).hexdigest() == meta["bps_sha256"]
    assert patch[:-12] == (PACK / f"{ed}.bps").read_bytes()[:-12]
    for i, (row, first, second) in enumerate(
        zip(data["entregas"], HOENN + KANTO, KANTO + HOENN, strict=True)
    ):
        assert (row["origem"], row["destino"]) == (first, second)
        assert row["v12"] == (2, 1, 2)[i % 3] and row["corrigida"] == 1
        read(z, ed, first, row["save"], second, (HOENN if i < 3 else KANTO)[: i % 3 + 1])
    records = json.loads((HERE / f"{ed}.json").read_bytes())
    for row, original in zip(data["capturas"], records["pesca"], strict=True):
        assert row == dict(vara=original["vara"], especie=original["especie"], origem=original["save"])
    print(ed, "· 6 baterias após o segundo fornecedor na v12")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute a conferência sem -O")
    with ZipFile(PACK.parent / "gen1-4-varas-sevii/native/saves.zip") as archive:
        assert len(archive.namelist()) == 18
        for ed in ("Normal", "Hard"):
            verify(archive, ed, v12=True)
    with ZipFile(HERE / "saves.zip") as archive:
        assert len(archive.namelist()) == 18
        for ed in ("Normal", "Hard"):
            verify(archive, ed)
    with ZipFile(HERE / "v12/saves.zip") as archive:
        assert len(archive.namelist()) == 12
        for ed in ("Normal", "Hard"):
            verify_v12(archive, ed)
