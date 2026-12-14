"""Confere o par do #240, as provas de campo e os controles que devem reprovar a base."""

import hashlib
import json
import sys
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "Aqui/integracao-ia1-pos-228"))
import conferir_lunar as lunar


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verificar(z, ed, registro):
    def ler(nome):
        return json.loads(z.read(nome))

    linha = registro["edicoes"][ed]
    rom = linha["sha256_publico"]
    assert (
        linha["sha256_jogar"] == linha["sha256_baixar"] == linha["sha256_roms"] == rom
    )
    assert sha((ROOT / "roms" / linha["arquivo"]).read_bytes()) == rom
    assert sha((HERE.parent / f"{ed}.zip").read_bytes()) == linha["provas_sha256"]
    assert linha["personagens"] == linha["saves_antigos"] == 17 and linha["mapas"] == 12

    salas = ler("Ginasios-235.json")[ed]
    rotas = ler("caminhos.json")[ed]
    assert salas["sha256"] == rotas["sha256"] == rom
    assert len(salas["salas"]) == 8
    for i, (s, r) in enumerate(zip(salas["salas"], rotas["salas"], strict=True)):
        assert r["evitando_treinador"] == [None] * 4
        assert s["lider"] == r["lider"]
        jogo = ler(f"ginasios/{ed}/{s['lider'].lower()}.json")
        assert jogo["rom_sha256"] == rom and jogo["interior"] == [87, i]
        assert jogo["walked_route"] == s["percurso"]
        assert jogo["steps_to_leader"] == s["passos"] == r["percurso"]
        assert jogo["steps_back_before_door"] == s["passos"] - 1
        assert jogo["save_continue_at"] in s["percurso"]
        assert jogo["reward_after_outside_continue"] and jogo["badge_and_tm_received"]
        assert jogo["leader_trainer"] == 1760 + i
        assert len(jogo["students"]) == len(jogo["sight"]) == 4
        for j, (a, b) in enumerate(zip(jogo["students"], jogo["sight"], strict=True)):
            assert a["trainer"] == b["trainer"] == 1769 + 4 * i + j
            assert a["distance"] == 3 and b["distance"] == 6
    direcoes = [s["sem_espelho"] for s in salas["salas"]]
    assert all(d.startswith("NONL") for d in direcoes)
    assert direcoes[4] == direcoes[7] and direcoes[6].startswith(direcoes[1])

    cidade = ler(f"saffron/{ed}.json")
    assert cidade["rom"] == rom and cidade["coordenadas"] == [24, 16]
    cedo = {
        "zero",
        "seis-mistas",
        "cinco-kanto",
        "seis-sem-celadon",
        "seis-sem-missao",
        "seis-sem-fuji",
    }
    assert set(cidade["fases"]) == cedo | {"seis", "seis-outra-ordem", "apos-vitoria"}
    for nome, fase in cidade["fases"].items():
        a = fase["antes"]
        assert a == fase["apos_continue"]
        assert a["vitoria_181b"] == (nome == "apos-vitoria")
        assert a["coerente"] == a["silph_liberada"] == (nome not in cedo)
        assert a["rockets_na_camera"] == ([] if a["vitoria_181b"] else [1, 2, 4])
        assert a["civis_na_camera"] == ([10] if a["vitoria_181b"] else [])

    combinado = ler("lunar/combination.json")[ed]
    assert combinado["current"] == rom and combinado["changes"] == 34445
    for tipo, versao in (("final", rom), ("233", combinado["test"])):
        pasta = f"lunar/{tipo}/{ed}"
        a = ler(f"{pasta}/alertas.json")
        assert a["rom"] == versao and len(a["cenas"]) == 7
        assert (
            a["terr"]["map_sha256"]
            == "31a8beb93e8a64f203816227ea4b560ec799b78d56acb171645134ea678ddc0e"
        )
        for cena in a["cenas"]:
            assert sha(z.read(f"{pasta}/{cena['arquivo']}")) == cena["sha256"]
        portos = a["cenas"][3:]
        assert len({p["save"] for p in portos}) == 1
        assert len({tuple(p["grupo_numero"]) for p in portos}) == 4
        assert all(
            p["rival"] == "BRENDAN" and p["var_4083"] == 0 and not any(p["insignias"])
            for p in portos
        )

    with ZipFile(lunar.OLD / "provas" / f"{ed}.zip") as base:
        saves = json.loads(base.read("partidas.json"))["saves"]
    trip, sea, gps, area, fauna = [
        ler(f"lunar/{k}-{ed}.json") for k in ("viagem", "surf", "gps", "area", "fauna")
    ]
    assert (
        gps["rom"] == area["rom"] == fauna["rom"] == sea["trial"] == combinado["test"]
    )
    lunar.legacy["check_trip"](ed, rom, saves, trip, sea)
    lunar.atlas(gps)
    lunar.habitat(ed, area, fauna)
    print(
        ed,
        "· publicação, 8 ginásios, 9 fases de Saffron, 4 portos e ensaio de Lavender conferidos",
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python sem -O.")
    registro = json.loads((HERE / "publicacao.json").read_bytes())
    assert registro["publicacao"]["teste_publico"] == "success"
    with ZipFile(HERE / "provas.zip") as z:
        assert z.testzip() is None
        for ed in ("Normal", "Hard"):
            verificar(z, ed, registro)
