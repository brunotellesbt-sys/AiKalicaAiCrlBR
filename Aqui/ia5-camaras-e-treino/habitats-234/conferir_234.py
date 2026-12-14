"""Reconcile the Gen 1–4 capture batteries, native rolls, AREA and the three pinned builds."""

import argparse
import csv
import io
from itertools import permutations
import json
from pathlib import Path
import struct
import sys
from zipfile import ZipFile, ZIP_DEFLATED

from habitats import HERE, ROOT, EDITIONS, validate, eligible, summarize, digest, numbers, path_for
from trechos import LANES, LUNAR, CONTROLS, TARGETS

sys.path.insert(0, str(ROOT / "tools/hoenn"))
from recover_ia6_avatar_saves import PAYLOAD, checksum, sections

PACK = ROOT / "mods/hoenn/gen1-4-golpes-manuais"
SEEDS = ROOT / "Aqui/provas-ia2-gen1-4"
BUNDLE = "provas.zip"


def latest(raw):
    assert len(raw) == 131072
    slot = max(
        (sections(raw, i) for i in (0, 1)), key=lambda s: struct.unpack_from("<I", raw, s[0] + 4092)[0]
    )
    for i in range(7):
        assert checksum(raw, slot[i]) == struct.unpack_from("<H", raw, slot[i] + 4086)[0]
    block = b"".join(raw[slot[i] : slot[i] + PAYLOAD] for i in range(1, 6))
    return block, raw[slot[6] : slot[6] + PAYLOAD]


def species(mon):
    pid, owner = struct.unpack_from("<II", mon)
    data = struct.pack("<12I", *(v ^ pid ^ owner for v in struct.unpack_from("<12I", mon, 32)))
    assert sum(struct.unpack("<24H", data)) & 65535 == struct.unpack_from("<H", mon, 28)[0]
    offset = list(permutations(range(4)))[pid % 24].index(0) * 12
    return struct.unpack_from("<H", data, offset)[0] & 2047


def saved(raw, seed, row):
    assert digest(raw) == row["save"] and digest(seed) == row["semente"]
    before, pc0 = latest(seed)
    block, pc = latest(raw)
    x, y, g, n = struct.unpack_from("<hhBB", block)
    assert [x, y] == row["batalha"] and g * 256 + n == row["mapa"]
    dex = row["especie"]
    assert block[0x452D + (dex - 1) // 8] & (1 << ((dex - 1) % 8))
    # The two seeds have different party sizes. Check the new Pokémon itself,
    # even when the species had previously been marked caught in the Pokédex.
    if before[564] == 6:
        assert block[564] == 6 and species(pc0[84:]) == 0 and species(pc[84:]) == dex
    else:
        assert before[564] == 2 and block[564] == 3 and species(block[568 + 200 :]) == dex


def walk(row, lane, allowed):
    mid, wet, left, y, right = lane
    assert (row["mapa"], row["agua"]) == (mid, wet)
    assert row["inicio"] == [left, y] and row["fim"] == [right, y]
    path = [left, *row["passos"]]
    assert len(path) > 1 and row["batalha"] == [path[-1], y] and row["especie"] in allowed
    assert all(abs(x - y0) == 1 and left <= y0 <= right for x, y0 in zip(path, path[1:]))
    assert row["retorno"] == [*range(path[-1] + 1, right + 1), *range(right - 1, left - 1, -1)]
    for (x, yy), dex in row.get("extras", []):
        assert left <= x <= right and yy == y and dex in allowed


def rolls(data, log, lunar):
    ids = (0x6006,) if lunar else TARGETS + CONTROLS
    assert set(log["mapas"]) == set(map(str, ids))
    total = 0
    for mid in ids:
        obs = log["mapas"][str(mid)]
        row = data["mapas"][str(mid)]
        assert obs["dono"] == row["dono"] and obs["habitat"] == sorted(r[0] for r in row["pontos"])
        assert len(obs["fases"]) == 3
        for phase, methods in enumerate(obs["fases"]):
            assert methods.keys() == row["metodos"].keys(), (mid, phase)
            for kind, counts in methods.items():
                assert sum(counts.values()) == 48 and min(counts.values()) > 0
                drawn = set(map(int, counts))
                assert drawn <= eligible(data, row, kind, phase), (mid, kind, phase)
                total += 48
    assert total == (288 if lunar else 4176)


def image(raw):
    assert raw.startswith(b"\x89PNG\r\n\x1a\n") and struct.unpack_from(">II", raw, 16) == (240, 160)


def menu(data, log, lunar, read):
    assert data["contagens"] == log["contagens"] and len(log["contagens"]) == 493
    assert sum(log["contagens"]) == (977 if lunar else 975)
    ids = (
        {456, 457, 488, 491, 492}
        if lunar
        else {r[0] for i in TARGETS for r in data["mapas"][str(i)]["pontos"]}
    )
    assert set(log["menu"]) == set(map(str, ids))
    for dex in ids:
        item = log["menu"][str(dex)]
        n = log["contagens"][dex - 1]
        assert item["registros"] == n and item["passos_zoom"] == (n * 2 if n > 1 else n)
        assert item["paginas"] == [min(32, n - j) for j in range(0, n, 32)]
        assert len(set(item["rodapes"])) == len(item["paginas"])
        for page in range(1, len(item["paginas"]) + 1):
            image(read(f"dex/campanha-{dex}-pagina-{page}.png"))
        if dex in (456, 457):
            assert n == (131 if lunar else 130) and item["centros_conferidos"] == n
            for index in (32, 99, 130):
                image(read(f"dex/campanha-{dex}-zoom-{index}.png"))


def check_ed(archive, ed, data, hashes, version):
    lunar = version == "#233"
    root = ("pos-240/" if version == "#240" else "") + ed + "/"
    lanes = LUNAR if lunar else LANES
    if version == "#240":
        lanes = {name: LANES[name] for name in ("10-terra", "10-mar")}
    validate(data, lunar)
    expected = hashes[ed]["rom_sha256"]
    seed = (SEEDS / f"24-insignias/{ed.lower()}-24-insignias.sav").read_bytes()
    prefix = root + ("proposta/" if lunar else "")

    # The #240 menu frames are byte-identical to #230. Keep one copy plus the new hashes.
    shared = json.loads(archive.read(root + "dex.json")) if version == "#240" else {}

    def read(name):
        if version == "#240" and name.startswith("dex/"):
            raw = archive.read(f"{ed}/{name}")
            assert digest(raw) == shared.pop(name)
            return raw
        return archive.read(prefix + name)

    log = json.loads(read("area.json"))
    phases = json.loads(read("fases.json"))
    assert log["rom"] == phases["rom"] == expected and log["save"] == phases["save"] == digest(seed)
    rolls(data, phases, lunar)
    menu(data, log, lunar, read)
    assert not shared
    rows = []
    for name, lane in lanes.items():
        base = root + ("lua/" if lunar else "campo/") + name
        row = json.loads(archive.read(base + ".json"))
        mid, wet, x, y, end = lane
        assert row["rom"] == expected and row["fase"] == (0 if name == "lua-inicio" else 2)
        source = (SEEDS / f"Route106-Luffy1-{ed}-atalho.sav").read_bytes() if name == "lua-inicio" else seed
        saved(archive.read(base + ".sav"), source, row)
        host = data["mapas"][str(mid)]
        walk(row, lane, eligible(data, host, wet, row["fase"]))
        (point,) = [(a, b) for s, _, a, b, _ in host["pontos"] if s == row["especie"]]
        for tag in ("inicio", "encontro", "captura", "continue", "leste", "volta"):
            image(archive.read(f"{base}-{tag}.png"))
        rows.append(
            [
                ed,
                version,
                name,
                numbers(mid),
                "Surf" if wet else "terra",
                x,
                y,
                end,
                *row["batalha"],
                len(row["passos"]),
                row["especie"],
                *point,
                row["save"],
            ]
        )
    return rows


def evidence(folder, roms=None, lua=None, rota240=None):
    table = io.StringIO()
    writer = csv.writer(table, delimiter="\t", lineterminator="\n")
    writer.writerow(
        "edicao base trecho mapa modo x_oeste y x_leste x_encontro y_encontro passos dex AREA_x AREA_y sha256_save".split()
    )
    archive = folder / BUNDLE
    assert (folder / "SHA256SUMS").read_text() == digest(archive.read_bytes()) + "  " + BUNDLE + "\n"
    with ZipFile(archive) as z:
        assert z.testzip() is None and len(z.namelist()) == len(set(z.namelist()))
        base, other = [json.loads(z.read(name)) for name in ("campanha.json", "lua.json")]
        assert base["encontros"] == other["encontros"] and base["habitats"] == other["habitats"]
        assert base["especiais"] == [
            [488, 24847, 182, 72, 1],
            [491, 24848, 182, 72, 1],
            [492, 25132, 68, 14, 1],
        ]
        assert other["especiais"] == [
            [488, 24847, 99, 32, 1],
            [491, 24848, 99, 32, 1],
            [492, 25132, 182, 72, 1],
        ]
        assert other["mapas"]["24582"]["pontos"] == [[456, 24582, 99, 35, 0], [457, 24582, 99, 35, 0]]
        for version, data, path, manifest in (
            ("#230", base, roms, PACK / "manifest.json"),
            ("#233", other, lua, HERE / "pr-233.json"),
            ("#240", base, rota240, PACK.parent / "gen1-4-npc-117/manifest.json"),
        ):
            hashes = json.loads(manifest.read_bytes())
            for ed in EDITIONS:
                if path:
                    raw = (path / path_for(ed)).read_bytes()
                    assert (
                        digest(raw) == hashes[ed]["rom_sha256"]
                        and summarize(raw, version == "#233") == data
                    )
                writer.writerows(check_ed(z, ed, data, hashes, version))
    return table.getvalue()


def pack(src, output, roms, lua, rota240):
    assert src.is_dir() and roms and lua
    output.mkdir(exist_ok=True, parents=True)
    archive = output / BUNDLE
    with ZipFile(archive, "x", ZIP_DEFLATED, compresslevel=9) as z:
        for name, folder, is_lunar in [("campanha.json", roms, False), ("lua.json", lua, True)]:
            z.writestr(
                name,
                json.dumps(
                    summarize((folder / path_for("Normal")).read_bytes(), is_lunar), separators=(",", ":")
                ),
            )
        for ed in EDITIONS:
            for file in sorted((src / ed).rglob("*")):
                if file.is_file() and file.suffix in (".json", ".png", ".sav"):
                    z.write(file, file.relative_to(src))
            newer = src / "pos-240" / ed
            frames = {}
            for file in sorted(newer.rglob("*")):
                if file.is_file() and file.suffix in (".json", ".png", ".sav"):
                    if file.parent.name == "dex" and file.suffix == ".png":
                        frames[file.relative_to(newer).as_posix()] = digest(file.read_bytes())
                    else:
                        z.write(file, file.relative_to(src))
            z.writestr(f"pos-240/{ed}/dex.json", json.dumps(frames, indent=2))
    (output / "SHA256SUMS").write_text(digest(archive.read_bytes()) + "  " + BUNDLE + "\n")
    (output / "capturas.tsv").write_text(evidence(output, roms, lua, rota240))


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--roms", type=Path)
    arg.add_argument("--lua", type=Path)
    arg.add_argument("--rota240", type=Path)
    arg.add_argument("--empacotar", type=Path, metavar="ORIGEM")
    arg.add_argument("--saida", type=Path)
    a = arg.parse_args()
    if a.empacotar:
        if not (a.saida and a.roms and a.lua and a.rota240):
            arg.error("Indique --saida, --roms, --lua e --rota240")
        pack(a.empacotar, a.saida, a.roms, a.lua, a.rota240)
    else:
        folder = a.saida or HERE
        assert evidence(folder, a.roms, a.lua, a.rota240) == (folder / "capturas.tsv").read_text()
    print(
        "Normal e Hard · 40 capturas no #230, 4 no ensaio do #233 e 4 no #240. Saves, fases, habitats e AREA conferidos."
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python sem -O")
    main()
