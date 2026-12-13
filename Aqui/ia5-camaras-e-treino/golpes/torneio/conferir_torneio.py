"""Verify the evidence without an emulator, optionally checking the compiled presets on #221 or #226."""

import argparse
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
import struct
from zipfile import ZipFile, ZIP_DEFLATED

from executar import (
    HERE,
    PATCH,
    LEVELS,
    EDITIONS,
    ROUTES,
    TEAM,
    INDICES,
    BANK,
    STRIDE,
    digest,
    hashes,
    seed_path,
    load,
    eligible,
    matrix,
    sources,
    legal,
    fix,
    apply,
)
from verificar import REF, PP, check_party, read_tsv
from nativo import families, decode_database, LAYOUT
from conferir import moves

HARDEN = [106, 0, 0, 0, 30, 0, 0, 0]
TABLES = sources()
NAMES = matrix()
PAST = read_tsv("golpes.tsv")


def read(folder, ed, suite, pack=PATCH):
    if suite == "harden":
        item = json.loads((folder / f"harden-{ed}.json").read_bytes())
    else:
        item = json.loads(gzip.decompress((folder / f"{suite}-{ed}.json.gz").read_bytes()))
    assert item["roms"] == hashes(ed, pack) and item["semente"] == digest(seed_path(ed).read_bytes())
    return item


def creation(report, ed, rom):
    # The JSON reference sorts tied levels by move ID, the ROM does not.
    # Compare the exact order from the earlier emulator samples as well.
    main = json.loads(gzip.decompress((HERE.parent / f"aprendizado-{ed}.json.gz").read_bytes()))["especies"]
    forms = json.loads(gzip.decompress((HERE.parent / "formas" / f"nativo-{ed}.json.gz").read_bytes()))[
        "formas"
    ]
    previous = {str(row["id"]): row["criacao"] for row in [*main.values(), *forms.values()]}
    db = decode_database(rom, LAYOUT) if rom is not None else None

    alternates = families()
    a, b = report["base"], report["corrigida"]
    assert set(a) == set(b) == set(map(str, NAMES))
    assert [key for key in a if a[key] != b[key]] == ["11"]
    for key, rows in b.items():
        sid = int(key)
        levels = range(1, 101) if sid == 11 else LEVELS
        assert set(rows) == set(a[key]) == set(map(str, levels))
        ref = REF["species"]
        origin = key if key in ref else str(alternates[sid])
        learn = ref[origin]["learnset"]
        for at, prior in previous[key].items():
            assert a[key][at] == prior
        if sid == 11:
            assert learn == [[0, 106]] and all(v == [0] * 8 for v in a[key].values())
            assert all(v == HARDEN for v in rows.values())
            continue
        for level, slots in rows.items():
            available = {m for at, m in learn if 0 < at <= int(level)}
            known = check_party(slots, PP)
            assert (
                known
                and set(known) <= available
                and len(set(known)) == len(known) == min(4, len(available))
            )
            if db is None:
                continue
            expected = []
            for at, m in db["species"][sid]["learnset"]:
                if 0 < at <= int(level) and m not in expected:
                    expected = (expected + [m])[-4:]
            assert expected and check_party(slots, PP) == expected, (key, level, slots, expected)
    assert sum(map(len, b.values())) == 3600


def campaign(report, rom):
    a, b = report["base"], report["corrigida"]
    assert a["consultas"] == b["consultas"]
    decisions = {}
    issues = defaultdict(list)
    legacy = Counter()
    totals = Counter()
    for before, after, (loc, level) in zip(a["cenarios"], b["cenarios"], ROUTES, strict=True):
        assert (before["mapa"], before["nivel"]) == (after["mapa"], after["nivel"]) == (loc, level)
        fixes = []
        for left, right, idx in zip(before["equipes"], after["equipes"], INDICES, strict=True):
            assert left[:2] == right[:2] and right[0] == idx
            for pos, (old, new) in enumerate(zip(left[2], right[2], strict=True)):
                sid, at, *slots = new
                assert 1 <= at <= 100 and old[:2] == new[:2] and sid in NAMES
                if old != new:
                    assert sid == 11 and old[2:] == [0] * 8 and slots == HARDEN
                    fixes.append(idx)
                known = check_party(slots, PP)
                assert known and len(set(known)) == len(known)
                totals[level] += 1
                legacy.update(m for m in known if m in PAST)
                for m in set(known) - legal(TABLES, sid, at):
                    decisions[f"{sid}/{at}/{m}"] = 0
                    if rom is not None:
                        ptr = struct.unpack_from("<I", rom, BANK - 0x08000000 + STRIDE * idx + 8)[0]
                        start = ptr - 0x08000000 + 36 * pos + 12
                        assert list(struct.unpack_from("<4H", rom, start)) == known + [0] * (4 - len(known))
                    issues[idx, right[1], pos + 1, sid, m].append((level, at))
        assert fixes == ([2781] if level == 6 else [2775, 2776, 2778, 2779, 3170, 3170, 3367, 3367]), fixes
    assert totals == {6: 4123, 40: 4123, 100: 4123}
    assert decisions == b["consultas"] and len(decisions) == 556
    assert len({k[0] for k in issues}) == 144 and len({k[3:] for k in issues}) == 189
    lines = [
        "registro\tnome\tposicao\tespecie\tid_golpe\tgolpe\tnivel_futuro\tjogador_6\tjogador_40\tjogador_100"
    ]
    cases = Counter()
    for (idx, name, pos, sid, m), samples in sorted(issues.items()):
        next_level = min((at for at, move in TABLES[str(sid)][0] if move == m), default=None)
        cases[bool(next_level)] += len(samples)
        assert all(next_level is None or at < next_level for _, at in samples)
        row = [idx, name, pos, NAMES[sid]["especie"], m, PP[str(m)]["key"], next_level or "-"]
        lines.append("\t".join(map(str, row + [dict(samples).get(level, "-") for _, level in ROUTES])))
    assert cases == {True: 371, False: 395} and len(legacy) == 42
    return lines, legacy


def tournament(report):
    data = report["corrigida"]
    assert data == report["base"]
    rows = load()
    pools = [[r["id"] for r in eligible(rows, 4, g)] for g in range(5)] + [[]]
    assert data["grupos"] == pools and list(map(len, pools)) == [61, 17, 20, 21, 17, 0]
    assert data["antes"] == data["depois"]
    for old, new, sid in zip(data["antes"], data["durante"], TEAM, strict=True):
        assert old[:2] == [sid, 60] and new == [sid, 50, *old[2:]]
        assert check_party(old[2:], PP)
    lines = ["id_pwt\tnome\tposicao\tespecie\tid_golpe\tgolpe\tnivel_aprendizado"]
    legacy = Counter()
    for idx, (trainer, name, code, team) in zip(pools[0], data["equipes"], strict=True):
        assert trainer == idx and code == 1589 + idx and name == rows[idx]["name"] and len(team) == 6
        for pos, ((sid, at, *slots), votes) in enumerate(team, 1):
            known = check_party(slots, PP)
            assert at == 50 and len(set(known)) == 4
            legacy.update(m for m in known if m in PAST)
            for m, v in zip(known, votes, strict=True):
                assert v == [int(m in legal(TABLES, sid, k)) for k in (50, 100)] and v[1] == 1
                if not v[0]:
                    level = min(l for l, mid in TABLES[str(sid)][0] if mid == m)
                    assert 50 < level <= 100
                    row = [idx, name, pos, NAMES[sid]["especie"], m, PP[str(m)]["key"], level]
                    lines.append("\t".join(map(str, row)))
    assert len(lines) == 18 and legacy == {324: 3, 485: 2, 218: 1}
    return lines, legacy


def battle(log, z, ed):
    empty = [0] * 8
    assert log["retomado"] == empty and log["evolucao"] == HARDEN
    assert log["turnos"] == [dict(defesa=[6, 7], pp=[30, 29]), dict(defesa=[12, 12], pp=[29, 28])]
    assert log["tutor"]["oferta"] == 106 and log["tutor"]["cogumelos"] == [2, 0]
    start = (23, 9, 14, 0)
    for label, where, wanted in [
        ("antigo", start, empty),
        ("inicio", start, HARDEN),
        ("fim", (7, 13, 35, 74), [106, 0, 0, 0, 28, 0, 0, 0]),
        ("tutor", (7, 6, 65, 1), HARDEN),
    ]:
        raw = z.read(f"{label}-{ed}.sav")
        sha = log[label] if label != "tutor" else log["tutor"]["save"]
        assert digest(raw) == sha and moves(raw, where, 11) == wanted


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path, nargs="?", default=HERE)
    p.add_argument("--roms", type=Path)
    p.add_argument("--gerar", action="store_true")
    p.add_argument("--rivais", action="store_true", help="Comparar com a base do #226")
    a = p.parse_args()
    pack = PATCH / "rivais" if a.rivais else PATCH
    dest = a.folder
    archive = dest / "baterias.zip"
    if a.gerar:
        assert a.roms and dest.resolve() != HERE
        with ZipFile(archive, "w", ZIP_DEFLATED) as z:
            for ed in EDITIONS:
                for label in ("antigo", "inicio", "fim", "tutor"):
                    name = f"{label}-{ed}.sav"
                    z.write(dest / name, name)
    combined = {}
    with ZipFile(archive) as z:
        assert len(z.namelist()) == 8
        for ed in EDITIONS:
            patch = (pack / f"{ed}.bps").read_bytes()
            row = json.loads((pack / "manifest.json").read_bytes())[ed]
            assert digest(patch) == row["bps_sha256"]
            rom = None
            if a.roms:
                rom = (a.roms / f"Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes()
                assert digest(rom) == row["parent_sha256"]
                assert apply(patch, rom) == fix(rom) and digest(fix(rom)) == row["rom_sha256"]
            creation(read(dest, ed, "criacao", pack), ed, rom)
            preset, past = campaign(read(dest, ed, "treinadores", pack), rom)
            pwt, other = tournament(read(dest, ed, "pwt", pack))
            battle(read(dest, ed, "harden", pack), z, ed)
            historical = ["id\tnome\tgrupo\tbanco_treinadores\tpwt"]
            for m in sorted(past.keys() | other.keys()):
                historical.append(f"{m}\t{PAST[m]['nome']}\t{PAST[m]['grupo']}\t{past[m]}\t{other[m]}")
            for label, lines in [("revisar", preset), ("nivel-pwt", pwt), ("historicos", historical)]:
                text = "\n".join(lines) + "\n"
                assert combined.setdefault(label, text) == text
            print(ed, "3600 criações, 5220 equipes, 61 adversários do PWT, 4 saves")
    for name, text in combined.items():
        f = dest / f"{name}.tsv"
        if a.gerar:
            f.write_text(text)
        assert f.read_text() == text
        print(name, len(text.splitlines()) - 1)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
