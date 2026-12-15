"""Verify the mGBA records for Nicolas without running the emulator."""

import argparse
from copy import deepcopy
import gzip
import json
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "manuais"))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "habitats-234"))
from conferir_manuais import observations, read
from conferir_234 import latest, species
from ensaiar import ROOT, EDITIONS, seed_path, digest
from linhagem_248 import nicolas

HERE = Path(__file__).resolve().parent
PACK = ROOT / "mods/hoenn/gen1-4-nicolas"
SEEDS = 9
SLAM = [75, 51, 79, 21, 25, 30, 15, 20]


def sweep(before, after):
    expected = deepcopy(before)
    assert len(before) == len(after) == 100
    assert [row["3358"][0][1] for row in before] == nicolas()
    for seed in range(SEEDS):
        changed = []
        retained = set()
        for row in expected:
            assert set(row) == {"3160", "3358"} and len(row["3358"]) == SEEDS
            first, second = row["3358"][seed]
            assert len(first) == len(second) == 10
            if second[0] != 71:
                continue
            assert second[2:] == SLAM
            if second[1] < 47:
                changed.append(second[1])
                second[5] = 282
            else:
                retained.add(second[1])
        assert sorted(changed) == list(range(30, 47))
        assert {47, 54} <= retained
    assert expected == after, "Diferença fora dos 153 quartos golpes previstos"


def campaign(before, after, ed):
    assert before == read(ed, "banco")[1]
    expected = deepcopy(before)
    hits = 0
    for scenario in expected["cenarios"]:
        if scenario["nivel"] != 40:
            continue
        for idx, _, team in scenario["equipes"]:
            if idx == 3358:
                assert team[1] == [71, 37, *SLAM]
                team[1][5] = 282
                hits += 1
    assert hits == 1 and expected["consultas"].pop("71/37/21") == 0
    assert expected == after, "Alteração inesperada no banco de treinadores"
    remaining = observations(after)
    assert len(remaining) == 384 and len({row[0] for row in remaining}) == 73
    assert observations(before) == remaining | {(3358, 2, "SPECIES_VICTREEBEL", 21, 40, 37)}


def saves(folder, report, original):
    seed, pc = latest(original)
    parties = []
    for name, filename in (("antes", "controle.sav"), ("depois", "retomada.sav")):
        version = report[name]
        resume = version["continue_save"]
        raw = (folder / filename).read_bytes()
        assert digest(raw) == resume["save"]
        block, box = latest(raw)
        assert resume["origem"] == [14, 0, 23, 9, 13, 1]
        assert struct.unpack_from("<hhBB", block) == struct.unpack_from("<hhBB", seed) == (23, 9, 14, 0)
        assert seed[564] == block[564] and box == pc
        assert seed[0x1E30:0x2198] == block[0x1E30:0x2198]
        for start in range(568, 568 + block[564] * 100, 100):
            assert species(block[start:]) == species(seed[start:])
        parties.append(block[564:1168])
        assert resume["equipes"] == [
            version["niveis"][at - 1]["3358"][0] for at in (40, 49, 50, 57, 100)
        ]
    # The in-game clock can update Pokérus between the seed and the save.
    assert parties[0] == parties[1]


def negatives(before, after):
    for at, trainer, slot, field, bad in (
        (49, "3358", 1, 5, 21),  # Slam one level early
        (50, "3358", 1, 5, 282),  # Knock Off one level too late
        (49, "3358", 1, 9, 19),  # wrong PP
        (49, "3358", 0, 5, 282),  # first teammate
        (49, "3160", 0, 1, 0),  # other Nicolas
    ):
        copy = deepcopy(after)
        team = copy[at - 1][trainer]
        if trainer == "3358":
            team = team[0]
        team[slot][field] = bad
        try:
            sweep(before, copy)
        except AssertionError:
            continue
        raise AssertionError((at, trainer, slot, field, "controle negativo aceito"))


def verify(folder, ed):
    row = json.loads((PACK / "manifest.json").read_bytes())[ed]
    data = json.loads(gzip.decompress((folder / "ensaio.json.gz").read_bytes()))
    seed = seed_path(ed).read_bytes()
    assert data["bateria"] == digest(seed)
    before, after = data["antes"], data["depois"]
    assert before["rom"] == row["parent_sha256"] and after["rom"] == row["rom_sha256"]
    sweep(before["niveis"], after["niveis"])
    negatives(before["niveis"], after["niveis"])
    campaign(before["banco"], after["banco"], ed)
    for suite in ("limites", "pwt"):
        assert after[suite] == read(ed, suite)[1]
    saves(folder, data, seed)
    print(
        ed,
        "· 900 equipes de Nicolas, 100 do homônimo, 5.220 do banco, limites, PWT e Continue conferidos.",
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python sem -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provas", type=Path, default=HERE)
    args = parser.parse_args()
    for edition in EDITIONS:
        verify(args.provas / edition, edition)
