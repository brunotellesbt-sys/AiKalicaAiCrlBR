"""Valida a campanha conjunta sem depender do emulador, compilador ARM ou rede."""

import json
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REGION = HERE.parent / "gen1-4-regiao-continue"
TESTS = ROOT / "Aqui/provas-ia2-gen1-4/crise-sootopolis"
BEFORE = ROOT / "Aqui/integracao-ia1-pos-210/provas/escadas.json"


def read(file):
    return json.loads(file.read_bytes())


def digest(data):
    return sha256(data).hexdigest()


def lorelei(ed, order, data, meta):
    with ZipFile(TESTS / "lorelei-publica" / f"{ed}.zip") as z:
        original = z.read(f"{order}/entrada.sav")
        old = json.loads(z.read(f"{order}/resultado.json"))
    with ZipFile(TESTS / "lorelei-porta" / f"{ed}.zip") as z:
        door = json.loads(z.read(f"{order}/resultado.json"))
    assert (data["edicao"], data["ordem"]) == (ed, order)
    assert old["rom_sha256"] == door["rom_sha256"] == meta["parent_sha256"]
    assert data["rom_sha256"] == meta["rom_sha256"] and data["bateria_sha256"] == digest(original)
    first = data["etapas"][0]
    assert first["tela"]["xy"] == [6, 7] and first["tela"]["grupo_numero"] == [35, 75]
    assert first["estado"]["insignias"] == [255, 255, 255]
    assert all((e["kanto"], e["secao"]) == (1, 137) for e in data["etapas"] if "tela" in e)
    battle, = [e for e in data["etapas"] if "duelo" in e]
    prior, = [e for e in old["etapas"] if "duelo" in e]
    walk, = [e for e in door["etapas"] if "duelo" in e]
    assert battle["treinador"] == walk["treinador"] == (1164 if order == "A" else 1470)
    assert prior["treinador"] == (1470 if order == "A" else 1164)
    assert [m["especie"] for m in battle["adversarios"]] == [86, 90, 79 if order == "A" else 220, 238, 131]
    assert battle["duelo"] == "lorelei" and battle["resultado"] == 1 and battle["ataques"]
    assert battle["estado_inicial"] == first["estado"] and data["controles"]


def routes(rows, before, target):
    assert len(rows) == len(before) == 14
    assert sum(len(r["branches"]) for r in rows) == 41
    for current, prior in zip(rows, before, strict=True):
        assert current["rom_sha256"] == target
        # A hora do SAVE muda. Exigir o mesmo percurso e as mesmas portas.
        assert current["old_sha256"] != current["save_sha256"]
        for field in ("old_sha256", "save_sha256"):
            assert len(bytes.fromhex(current[field])) == 32
        assert current == dict(prior, rom_sha256=target, old_sha256=current["old_sha256"],
                               save_sha256=current["save_sha256"])


def check(ed):
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    meta = read(HERE / "manifest.json")[ed]
    prior = read(BEFORE)[ed]
    league = read(REGION / "manifest.json")[ed]
    assert meta["parent_sha256"] == league["parent_sha256"] == prior["patch"]["parent_sha256"]
    assert meta["league_sha256"] == league["rom_sha256"]
    assert meta["halls_sha256"] == prior["patch"]["rom_sha256"]
    assert meta["changed_bytes"] == {"halls": 12642, "continue": 42}
    assert digest((HERE / f"{ed}.bps").read_bytes()) == meta["bps_sha256"]
    data = read(HERE / "native" / f"{ed}.json")
    target = meta["rom_sha256"]
    assert data["maps"] == dict(read(REGION / f"{ed}.json"), rom_sha256=target)
    assert len(data["maps"]["retomadas"]) == 117
    for order in "AB":
        lorelei(ed, order, data["lorelei"][order], meta)
    routes(data["routes"], prior["salas"], target)
    assert data["panoramas"] == {
        str(row["room"][1]): {"tiles_checked": 484, "unchanged_inner_pixels": 85504}
        for row in data["routes"]
    }
    trip, previous = data["campaign"], prior["campanha"]
    assert trip["rom_sha256"] == target and trip["edition"] == ed
    assert trip["legacy"] == previous["legacy"] and trip["locked"] == previous["locked"]
    assert len(trip["paths"]) == 3
    for path, old in zip(trip["paths"], previous["paths"], strict=True):
        for case, ref in zip(path["captures"], old["captures"], strict=True):
            assert len(bytes.fromhex(case["save_sha256"])) == 32
            assert case == dict(ref, save_sha256=case["save_sha256"])
        assert path == dict(old, captures=path["captures"])
    return meta


def install(base, ed, apply):
    meta = check(ed)
    assert digest(base) == meta["parent_sha256"]
    delta = (HERE / f"{ed}.bps").read_bytes()
    result = apply(delta, base)
    assert len(result) == len(base) == 33554432 and digest(result) == meta["rom_sha256"]
    assert result[0x90495C:0x9098B4] == base[0x90495C:0x9098B4]
    code = run_path(str(REGION / "regiao.py"))
    assert digest(code["fix"](base)) == meta["league_sha256"]
    # Restaurar os 42 bytes deve reproduzir a montagem do #218 sem nenhuma outra diferença.
    offset, old = code["OFFSET"], code["OLD"]
    halls = result[:offset] + old + result[offset + len(old):]
    assert digest(halls) == meta["halls_sha256"] and code["fix"](halls) == result
    return result


if __name__ == "__main__":
    for edition in ("Normal", "Hard"):
        check(edition)
        print(edition, "· 117 retomadas, 2 duelos de Lorelei, 14 vestíbulos e 41 passagens")
