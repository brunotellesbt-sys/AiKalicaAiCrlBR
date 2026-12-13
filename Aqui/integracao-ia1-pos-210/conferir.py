"""Conferir as provas de Lavender e os 56 arquivos de bateria sem executar o emulador."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import struct
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROOFS = HERE / "provas"
PACKS = ROOT / "mods/hoenn"
sys.path.insert(0, str(ROOT / "tools/hoenn"))
from recover_ia6_avatar_saves import checksum, sections

latest = run_path(str(ROOT / "Aqui/ia5-camaras-e-treino/varas/conferir.py"))["latest"]

openings = run_path(str(HERE / "aberturas.py"))["run"]
ROOMS = {488: ((4, 19, 97, 15), 0x1B0C), 491: ((15, 5, 97, 16), 0x1AFB),
         492: ((12, 27, 98, 44), 0x1AF2)}


def read(file, ed):
    return json.loads(file.read_bytes())[ed]


def flag(block, n):
    return bool(block[0x1E30 + n // 8] & (1 << (n % 8)))


def caught(block, dex):
    n = dex - 1
    return bool(block[0x452D + n // 8] & (1 << (n % 8)))


def battery(z, ed, name, expected, point, count):
    data = z.read(f"{ed}/{name}")
    assert len(data) == 131072 and sha256(data).hexdigest() == expected
    key, block = latest(data)
    assert struct.unpack_from("<hhBB", block) == point
    assert struct.unpack_from("<H", block, 0x2198 + 2 * 0xDC)[0] == (10 if name == "Darkrai-161.sav" else 12)
    assert [sum(flag(block, base + i) for i in range(8)) for base in (0xB5D, 0x1AB0, 0x1040)] == count
    return key, block


def darkrai(data, expected):
    slots = [sections(data, n) for n in (0, 1)]
    current = max(slots, key=lambda s: struct.unpack_from("<I", data, s[0] + 4092)[0])
    start = current[6]
    assert checksum(data, start) == struct.unpack_from("<H", data, start + 4086)[0]
    # Four-byte box header followed by 80 bytes per slot. Darkrai is second.
    specimen = data[start + 84:start + 164]
    pid, trainer = struct.unpack_from("<II", specimen)
    words = [word ^ pid ^ trainer for word in struct.unpack_from("<12I", specimen, 32)]
    growth = (0,) * 6 + (1, 1, 2, 3, 2, 3) * 3
    assert words[3 * growth[pid % 24]] & 0x7ff == 491
    total = sum((word >> 16) + (word & 0xffff) for word in words)
    assert total & 0xffff == struct.unpack_from("<H", specimen, 28)[0]
    assert expected == dict(local="PC", posicao=2, dex=491, sha256=sha256(specimen).hexdigest())


def saves(z, ed, report):
    files = report["arquivos"]
    a, b = (report["testes"][k] for k in ("publica", "piloto"))
    assert len(files) == 5 and all(a[k] == b[k] for k in ("inicio", "antes", "liga"))
    key, early = battery(z, ed, "Pallet.sav", files["Pallet.sav"], (2, 5, 38, 0), [0, 0, 0])
    assert not any(i == 710 and q ^ key for i, q in struct.iter_unpack("<HH", early[0xF10:0x1090]))
    assert a["inicio"] == {"inicial": 7, "quantidades": [0, 1, 1, 1]}
    _, low = battery(z, ed, "Lua.sav", files["Lua.sav"], (14, 19, 83, 5), [7, 8, 8])
    assert not any(caught(low, d) for d in (488, 491))
    assert [(r["dex"], r["resultado"]) for r in a["antes"]] == [(488, "bloqueio"), (491, "bloqueio")]
    name = "Darkrai-161.sav"
    _, legacy = battery(z, ed, name, files[name], ROOMS[491][0], [8, 8, 8])
    assert caught(legacy, 491) and flag(legacy, ROOMS[491][1])
    darkrai(z.read(f"{ed}/{name}"), a["legado"]["darkrai"])
    assert a["legado"]["darkrai"] == b["legado"]["darkrai"]
    assert a["legado"]["exterior"] == [92, 36, 20, 18] and b["legado"]["exterior"] == [99, 1, 34, 20]
    for order, title, dex in (("A", "Hoenn", 488), ("B", "Kanto", 491)):
        row = a["liga"][order]
        name = f"{order}-atual.sav"
        key, block = battery(z, ed, name, files[name], (6, 6, 1, 1), [8, 8, 8])
        assert (flag(block, 0xB5A), flag(block, 0x1AC2)) == (order == "A", order == "B")
        assert row["titulo"] == title and row["sala"]["dex"] == dex and row["sala"]["resultado"] == "batalha"
        assert sha256(block[0x238:0x238 + 600]).hexdigest() == row["equipe"]
        items = struct.iter_unpack("<HH", block[0x560:0x560 + 4 * 620])
        assert sorted([i, q ^ key] for i, q in items if 792 <= i <= 794) == row["itens"] == [
            [792, 1], [793, 1], [794, 1]
        ]


def battles(z, ed, report):
    sites = {"Genesis-Mewtwo": (5, 5, 97, 51), "Cerulean": (7, 13, 35, 74)}
    for row, site in zip(report["mewtwo"], sites, strict=True):
        assert row["primeiro"] == site and row["segundo"] in sites.keys() - {site}
        refusal = "ator ausente" if site == "Cerulean" else "espécie já capturada"
        assert row["segundo_apos_continue"] == refusal
        _, block = battery(z, ed, site + ".sav", row["save_sha256"], sites[site], [8, 8, 8])
        assert row["dex"] == 150 and row["resultado_batalha"] == 7 and caught(block, 150)
    for row, dex in zip(report["retorno"], ROOMS, strict=True):
        assert row["dex"] == dex and row["reabriu_apos_fuga"] and row["reabriu_apos_nocaute"]
        assert not row["reabriu_apos_captura"]
        point, bit = ROOMS[dex]
        for action in ("fuga", "nocaute", "captura"):
            _, block = battery(z, ed, f"{dex}-{action}.sav", row["saves"][action], point, [8, 8, 8])
            assert caught(block, dex) == flag(block, bit) == (action == "captura")


def stairs(report, ed, release):
    patch, campaign = report["patch"], report["campanha"]
    assert patch["parent_sha256"] == release["rom_sha256"]
    assert campaign["rom_sha256"] == patch["rom_sha256"] and campaign["edition"] == ed
    assert patch["bytes_changed"] == 12642
    halls = report["salas"]
    assert [r["room"] for r in halls] == [[83, n] for n in (*range(10), 11, 13, 15, 17)]
    assert halls[5]["outside"] == [92, 36] and halls[5]["exit"] == [20, 18]
    assert all(r["old_sha256"] != r["save_sha256"] for r in halls)
    rooms = [b["room"] for r in halls for b in r["branches"]]
    assert sorted(rooms) == [[97, n] for n in range(41)]
    assert [r["dex"] for r in campaign["legacy"]] == list(ROOMS)
    assert set(campaign["locked"]) == {str(d) for d in ROOMS}
    paths = campaign["paths"]
    assert [r["area"] for r in paths] == [[182, 72], [182, 72], [68, 14]]
    assert [r["outside"] for r in paths] == [[20, 18], [20, 18], [5, 6]]
    assert [[c["dex"] for c in r["captures"]] for r in paths] == [[488, 491], [491, 488], [492]]


def verify(folder):
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    with ZipFile(folder / "saves.zip") as refs, ZipFile(folder / "batalhas.zip") as fights:
        assert len(refs.namelist()) == 10 and len(fights.namelist()) == 22
        for ed in ("Normal", "Hard"):
            release = read(PACKS / "gen1-4-fachadas-tutor/manifest.json", ed)
            publication = read(PROOFS / "publicacao.json", "edicoes")[ed]
            assert publication["sha256_publico"] == release["rom_sha256"]
            assert publication["sha256_jogar"] == publication["sha256_baixar"] == release["rom_sha256"]
            assert publication["sha256_base_210"] == release["parent_sha256"]
            assert publication["bps_sha256"] == release["bps_sha256"] and publication["bytes"] == 33554432
            report = read(folder / "encontros.json", ed)
            group = read(folder / "referencias.json", ed)
            trip = json.loads((folder / ed / "resultado.json").read_bytes())
            camera = json.loads((folder / ed / "cameras.json").read_bytes())
            assert release["rom_sha256"] == report["campanha"] == group["publica"] == trip["base_sha256"]
            assert report["piloto_atual"] == group["piloto"] == trip["private_sha256"] == camera["rom_sha256"]
            source = read(PACKS / "gen1-4-varas-sevii/manifest.json", ed)
            prior = ROOT / "Aqui/provas-gen1-4/ia4/lavender/piloto/v12" / ed / "resultado.json"
            assert report["piloto_205"] == json.loads(prior.read_bytes())["private_sha256"]
            assert report["base_205"] == source["parent_sha256"]
            assert report["base_210"] == release["parent_sha256"] == source["rom_sha256"]
            assert (report["bytes_piloto"], report["bytes_campanha"]) == (13552, 2607)
            assert report["bytes_area"] == [9457952, 9457953, 9458112, 9458113, 9465344, 9465345]
            assert trip["edition"] == ed and trip["beach"]["connected_sand"] == 161
            assert sum(trip["terrain_checked"].values()) == 2352
            assert [r["dex"] for r in trip["legacy"]] == list(ROOMS)
            assert trip["legacy"][1]["save_sha256"] == group["arquivos"]["Darkrai-161.sav"]
            assert trip["locked"] == {str(d): dict(hoenn=7, kanto=8, resultado="mensagem de bloqueio")
                                      for d in ROOMS}
            assert [r["area_dex"] for r in trip["paths"]] == [491, 488, 492]
            assert [r["outside"] for r in trip["paths"]] == [[34, 20], [34, 20], [20, 18]]
            assert camera["positions"] == 120 and len(camera["phases"]) == 8
            assert trip["surf_saves"]["lap"]["steps"] == 46 and trip["cerulean"]["restored_cells"] == 920
            assert [r["x"] for r in trip["old_border"]] == list(range(1, 7))
            assert [r["area"] for r in trip["paths"]] == [[99, 32], [99, 32], [182, 72]]
            assert [[c["dex"] for c in r["captures"]] for r in trip["paths"]] == [[488, 491], [491, 488], [492]]
            stairs(read(PROOFS / "escadas.json", ed), ed, release)
            openings(ed, folder)
            saves(refs, ed, group)
            battles(fights, ed, report)
            print(ed, "· 5 referências, 11 saves de batalha, 6 travessias e 8 fases da água")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?", default=PROOFS)
    verify(parser.parse_args().folder)
