"""Verify the two reports and the battery saves without a ROM or emulator."""

from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from conferir import ROOT, checksum, latest_slot, moves

PACK = ROOT / "mods/hoenn/gen1-4-reaprendizado"
EMPTY = [4, 0, 0, 0]  # Rare Candy, Heart Scale, Tiny Mushroom, Big Mushroom
COSTS = {
    "fallarbor": ([4, 1, 0, 0], EMPTY),
    "pequenos": ([4, 0, 2, 0], EMPTY),
    "grande": ([4, 0, 0, 1], EMPTY),
    "escolher-pequenos": ([4, 0, 3, 2], [4, 0, 1, 2]),
    "escolher-grande": ([4, 0, 3, 2], [4, 0, 3, 1]),
}
CONTROL = {"original": 0, "insuficiente": None, "sem-golpes": 1, "cancelar-1": 0, "cancelar-2": 1}


def battery(data, digest, position, expected, stock):
    assert len(data) == 131072 and sha256(data).hexdigest() == digest
    slot = latest_slot(data)
    for offset in slot.values():
        assert checksum(data, offset) == struct.unpack_from("<H", data, offset + 4086)[0]
    assert data[slot[1] + 568 + 84] == 42
    assert moves(data, position, species=260) == expected
    key = struct.unpack_from("<H", data, slot[0] + 0xB4)[0]
    base = slot[1] + 0x560
    bag = list(struct.iter_unpack("<HH", data[base : base + 620 * 4]))
    assert [sum(q ^ key for i, q in bag if i == item) for item in (102, 152, 137, 138)] == stock


def verify(ed, z, *, combined=False):
    pack = PACK.parent / "gen1-4-fachadas-tutor" if combined else PACK
    reports = pack / "native" if combined else HERE
    result = json.loads((reports / f"{ed}.json").read_bytes())
    manifest = json.loads((pack / "manifest.json").read_bytes())[ed]
    assert all(result[key] == digest for key, digest in manifest.items())
    base = json.loads((PACK.parent / "gen1-4-varas-sevii/manifest.json").read_bytes())[ed]
    assert manifest["parent_sha256"] == base["rom_sha256"]
    assert manifest["bps_sha256"] == sha256((pack / f"{ed}.bps").read_bytes()).hexdigest()
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    assert result["semente"] == sha256(seed.read_bytes()).hexdigest()
    pp = 9 if ed == "Normal" else 8
    initial = [89, 58, 57, 249, 0, 0, pp, 15]
    learned = [330, 58, 57, 249, 10, 0, pp, 15]
    restored = [89, 58, 57, 249, 10, 0, pp, 15]
    assert set(result["controles"]) == set(CONTROL)
    for name, index in CONTROL.items():
        count = 1 if name == "insuficiente" else 2
        assert result["controles"][name] == dict(bolsa=[4, 0, count, 0], slot=index)
    for name in ("antes", "depois"):
        row = result[name]
        assert row["inicio"] == row["recusa"] == initial and row["aceitou"] == learned
        assert row["icones"] == [0, 1, 1, 0, 1]
        battery(z.read(f"{ed}/{name}.sav"), row["save"], (23, 9, 14, 0), learned, EMPTY)
    assert set(result["tutores"]) == set(COSTS)
    for name, (before, after) in COSTS.items():
        row = result["tutores"][name]
        assert row["antes"] == before and row["depois"] == after
        assert row["golpes"] == restored and row["icones"] == [0, 0, 0, 2, 1] and row["surf"]
        position = (4, 5, 5, 7) if name == "fallarbor" else (7, 6, 65, 1)
        battery(z.read(f"{ed}/{name}.sav"), row["save"], position, restored, after)
    battle = result["batalha"]
    x, y = battle["posicao"]
    assert 29 <= x <= 31 and y == 14
    restored[4] = 8 if battle["habilidade"] == 46 else 9
    assert battle["pp"] == [10, restored[4]] and battle["golpes"] == restored
    if battle["habilidade"] == 26:
        assert battle["hp"][0] == battle["hp"][1]
    battery(z.read(f"{ed}/rusturf.sav"), battle["save"], (x, y, 24, 4), restored, EMPTY)
    print(ed, "· 8 saves, 5 controles, 5 pagamentos, Surf e PP de Earthquake conferidos")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    with ZipFile(HERE / "saves.zip") as z:
        assert len(z.namelist()) == 16
        for ed in ("Normal", "Hard"):
            verify(ed, z)
