"""Check the saved mGBA evidence without a ROM, emulator or third-party packages."""

from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
PACK = HERE.parents[2] / "mods/hoenn/gen1-4-eon-ticket"


def verify_archive(edition, prefix, names):
    with ZipFile(HERE / f"{prefix}-{edition}.zip") as z:
        assert len(z.namelist()) == len(names)
        for name, expected in names.items():
            data = z.read(f"{edition}/{name}.sav")
            assert len(data) == 131072 and sha256(data).hexdigest() == expected, (edition, name)


def check(edition, species):
    manifest = json.loads((PACK / "recuperacao.json").read_bytes())[edition]
    birth = json.loads((PACK.parent / "gen1-4-birth-island/manifest.json").read_bytes())[edition]
    recovery = json.loads((HERE / f"recuperacao-{edition}.json").read_bytes())
    trips = json.loads((HERE / f"viagens-{edition}.json").read_bytes())
    assert (
        sha256((PACK / f"{edition}-recuperacao.bps").read_bytes()).hexdigest() == manifest["patch_sha256"]
    )
    assert manifest["parent_sha256"] == recovery["v11"] == birth["parent"]
    assert manifest["birth_sha256"] == birth["target"]
    assert manifest["rom_sha256"] == recovery["candidata"] == trips["candidata"]
    lost = recovery["perda"]
    restored = recovery["recuperacao"]
    assert lost["falha"]["nova_tentativa"] == dict(pendente=0, autorizado=True, quantidade=0)
    assert restored["save_recuperado"] == trips["recuperado"] and restored["especie"] == species
    assert restored["primeiro_embarque"] and restored["quantidade"] == 1
    assert len(recovery["locais"]) == len({r["mapa"] for r in recovery["locais"]}) == 17
    assert all(r["quantidade"] == 1 and r["retorno"] == r["escada_1f"] for r in recovery["locais"])
    assert {r["caso"] for r in recovery["controles"]} == {
        "sem_autorizacao",
        "apresentado",
        "nocaute",
        "captura",
        "bolsa",
        "pc",
    }
    verify_archive(
        edition,
        "recuperacao",
        {
            "perda": lost["falha"]["save_apos_falha"],
            "antes-1f": lost["save_1f"],
            "sem-espaco": restored["save_sem_espaco"],
            "recuperado": trips["recuperado"],
            "ilha": restored["save_ilha"],
        },
    )
    v = trips["vermilion"]
    assert v["desembarque"] == [36, 58] and v["retorno"] == [37, 5] and v["posicao_final"] == [23, 32]
    assert v["bolsa"] == dict(SS=1, Eon=1, Aurora=1, OldSeaMap=0)
    assert [[leg["opcao"] for leg in route] for route in trips["lilycove"]] == [[2, 4], [4, 2], [6, 2, 4]]
    for route in trips["lilycove"]:
        for leg in route:
            assert leg["mapa"] == {2: [26, 9], 4: [26, 59], 6: [13, 10]}[leg["opcao"]]
            assert leg["posicao" if leg["opcao"] == 6 else "retorno"] == [8, 11]
    verify_archive(
        edition,
        "viagens",
        {
            "ambos": trips["ambos"],
            "vermilion": v["save_porto"],
            "triangulo": v["save_triangulo"],
            "retorno": v["save_retorno"],
            **{f"porto-{route[0]['opcao']}": route[0]["save"] for route in trips["lilycove"]},
        },
    )
    migration = json.loads((HERE / f"migracao-{edition}.json").read_bytes())
    delta = PACK / f"{edition}-apos-191.bps"
    assert sha256(delta.read_bytes()).hexdigest() == manifest["delta_sha256"]
    assert migration["origem"] == birth["target"] and migration["candidata"] == trips["candidata"]
    assert migration["perda"] == lost["falha"]["save_apos_falha"]
    assert migration["apos-191"]["estado"] == lost["falha"]["nova_tentativa"]
    assert migration["reposicao"]["estado"] == dict(pendente=0, autorizado=True, quantidade=1)
    verify_archive(edition, "migracao", {k: migration[k]["save"] for k in ("apos-191", "reposicao")})
    print(f"{edition} · 14 saves, 17 balcões, 6 controles, Lilycove e Vermilion conferidos")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute sem -O para manter os testes ativos")
    check("Normal", 381)
    check("Hard", 380)
