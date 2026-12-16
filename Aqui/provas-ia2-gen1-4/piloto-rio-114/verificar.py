"""Conferência independente das baterias, passos, capturas e coordenadas do piloto."""

from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile
from ensaio import ARCHIVE, BASE, PILOT
from costa import RIVER, SEA, SOUTH, NORTH, REVERSE
from water_path_saves import slots

FOLDER = Path(__file__).resolve().parent


def sha(raw):
    return sha256(raw).hexdigest()


def check():
    if not __debug__:
        raise RuntimeError("Usar Python sem -O.")
    assert sha((BASE / "provas.zip").read_bytes()) == ARCHIVE
    with ZipFile(BASE / "provas.zip") as seeds, ZipFile(FOLDER / "provas.zip") as proof:
        assert proof.testzip() is None
        assert all(
            Path(name).suffix in (".json", ".png", ".sav", ".txt")
            for name in proof.namelist()
        )

        def read(case, seed, report=None):
            folder = case.rpartition("/")[0] + "/"
            if report is None:
                report = json.loads(proof.read(case))
            assert sha(seed) == report["seed"]
            last = slots(seed)[1]
            for f, h in report["files"].items():
                content = proof.read(folder + f)
                assert sha(content) == h
                if f.endswith(".sav"):
                    prev, saved = slots(content)
                    assert prev == last and saved != prev
                    last = saved
            return report

        for ed in PILOT:
            old = json.loads(proof.read(f"baterias/{ed}/resumo.json"))
            assert old["rom"] == PILOT[ed] and len(old["cases"]) == 12
            assert sum(len(row["saves"]) for row in old["cases"].values()) == 16
            for name, row in old["cases"].items():
                read(
                    f"baterias/{ed}/{name}/registro",
                    seeds.read(f"{ed}/{name}.sav"),
                    row,
                )
            original = json.loads(seeds.read(f"{ed}/mar/percurso.json"))
            sea = old["cases"]["mar/mar"]
            assert "saida-livre.png" in sea["files"]
            assert sea["atlas"] == original["atlas"]
            assert len(sea["steps"]) == 624
            assert [s[0] for s in sea["steps"]] == [s[0] for s in original["steps"]]
            assert [s[:6] for s in sea["track"][1:]] == [
                s[:6] for s in original["track"]
            ]
            assert (
                sum(x[:2] != y[:2] for x, y in zip(sea["track"], sea["track"][1:]))
                == 34
            )
            for mode in ("mar", "sem", "com"):
                seed = seeds.read(
                    f"{ed}/{mode}/" + ("mar.sav" if mode == "mar" else "rio.sav")
                )
                if mode != "com":
                    bad = read(f"geometria/{ed}/{mode}/sonda.json", seed)
                    if mode == "mar":
                        assert not bad["steps"] and "falha.png" in bad["files"]
                    else:
                        for zoom in ("1x", "2x"):
                            assert bad["atlas"]["origem-atlas-" + zoom][4:6] == [17, 76]
                            assert bad["atlas"]["01-atlas-" + zoom][4:6] == [21, 70]
                    for lane, folder in enumerate(("corrigido", "linha18", "linha19")):
                        d = read(f"{folder}/{ed}/{mode}/sonda.json", seed)
                        first, last = (SEA, RIVER) if mode == "mar" else (RIVER, SEA)
                        assert (
                            d["rom"] == PILOT[ed] and len(d["steps"]) == 130 + 2 * lane
                        )
                        assert len(d["saves"]) == 4 and len(d["atlas"]) == 26
                        assert (
                            tuple(d["track"][0][:4])
                            == tuple(d["track"][-1][:4])
                            == first
                        )
                        assert tuple(d["saves"]["save-65"][:4]) == (
                            *last[:3],
                            last[3] + lane,
                        )
                        keys = [k for k, _ in d["steps"]]
                        trip = (
                            "R" * 65 + "L" * 65
                            if mode == "mar"
                            else "L" * 65 + "R" * 65
                        )
                        assert keys == list("D" * lane + trip + "U" * lane)
                        assert all(v[4] == 8 and v[5] >> 12 == 1 for v in d["track"])
                        positions = [tuple(d["track"][i][:4]) for _, i in d["steps"]]
                        path = [first, *positions]
                        assert path == path[::-1]
                        assert sum(x[:2] != y[:2] for x, y in zip(path, path[1:])) == 2
                        for key, row in d["atlas"].items():
                            g, n, x, y, a, b, zoom, *_ = row
                            assert zoom == int(key.endswith("2x"))
                            pos = key.split("-")[0]
                            assert [g, n, x, y] == list(
                                path[lane + (0 if pos == "origem" else int(pos))]
                            )
                            if (g, n) == (0, 29):
                                assert (x, y, a, b) == (
                                    0,
                                    16 + lane,
                                    16 if lane else 17,
                                    76,
                                )
                            else:
                                assert (g, n, y) == (95, 67, 17 + lane)
                                i = max(x - 7, 0)
                                dx = 3 if lane else 4
                                assert (a, b) == (
                                    13 + (dx * i + 32) // 64,
                                    70 + (6 * i + 32) // 64,
                                )
                if mode == "mar":
                    continue
                (hit,) = [
                    f
                    for f in proof.namelist()
                    if f.startswith(f"viagens/{ed}/{mode}")
                    and f.endswith("/ligacao.json")
                ]
                d = read(hit, seed)
                assert d["rom"] == PILOT[ed] and len(d["steps"]) == 884
                assert len(d["saves"]) == 4 and len(d["atlas"]) == 8
                assert all(v[4] == 8 and v[5] >> 12 == 1 for v in d["track"])
                assert (
                    sum(x[:2] != y[:2] for x, y in zip(d["track"], d["track"][1:]))
                    == 38
                )
                commands = ""
                for name, target in [("rota115", SOUTH), ("cinnabar", NORTH)]:
                    path = d["routes"][name]
                    assert len(path) == (154 if name == "rota115" else 288)
                    assert tuple(d["saves"][name][:4]) == target
                    assert tuple(d["saves"]["volta-" + name][:4]) == RIVER
                    commands += path + "".join(REVERSE[k] for k in reversed(path))
                assert "".join(v[0] for v in d["steps"]) == commands
            print(
                ed,
                "· 12 baterias antigas, 2 viagens longas, 6 travessias curtas e 48 ciclos de SAVE e Continue",
            )


if __name__ == "__main__":
    check()
