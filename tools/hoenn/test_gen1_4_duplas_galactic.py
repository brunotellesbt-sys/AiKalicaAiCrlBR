"""Contrasta as batalhas nas duas versões e verifica os dois slots de cada SAVE."""
from hashlib import sha256
import json
from runpy import run_path
from struct import unpack_from
from unittest import TestCase, main
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer
from test_gen1_4_estabilidade_c import ORBS, PAYLOAD, PROOF, ROOT, check, slots, verify_state

LAYER = "gen1-4-duplas-galactic"
BUILD = run_path(str(ROOT / "mods/hoenn" / LAYER / "montar.py"))
DUELS = [(1563, 1566, 1625), (1565, 1564, 1626), (1567, None, None), (None, None, None)]
CYCLES = [("retorno", [83, 21], [15, 34]), ("navio", [24, 66], [36, 3]), ("premios", [83, 21], [15, 11])]


def battles(event, start, outcomes):
    rounds = event["rodadas"]
    check(len(rounds) == len(outcomes), "quantidade de batalhas")
    for i, (battle, outcome) in enumerate(zip(rounds, outcomes), start):
        check(battle["etapa"] == i and battle.get("resultado") == outcome, "resultado da batalha")
        check((battle["treinador"], battle.get("segundo"), battle.get("parceiro")) == DUELS[i],
              "treinadores e parceiro")
        if i == 3:
            check([m["especie"] for m in battle["adversarios"]] == [487], "Giratina")


def verify(read, edition, target, before, digest, seed):
    log = json.loads(read("resultado.json"))
    check((log["edicao"], log["rom"], log["alvo"]) == (edition, digest, target), "ROM ou alvo")
    check(log["origem"] == sha256(seed).hexdigest(), "bateria de origem")
    prev = slots(seed)[1]
    initial = log["inicio"]
    verify_state(prev, initial, 18, [0] * 6)
    fights = [e for e in log["etapas"] if "duelo" in e]
    saves = [e for e in log["etapas"] if "save" in e]
    screens = {e["tela"]["arquivo"]: e for e in log["etapas"] if "tela" in e}
    for name in screens:
        png = read(name)
        check(png.startswith(b"\x89PNG\r\n\x1a\n") and unpack_from(">II", png, 16) == (240, 160), name)
    loss = fights[0]
    if before:
        battles(loss, 0, [1] * target + [2, None])
        check(loss["etapas"] == list(range(target + 2)), "avanço indevido original")
        return

    check([f["duelo"] for f in fights] == ["desafio", "revanche"], "tentativas")
    retry = fights[1]
    battles(loss, 0, [1] * target + [2])
    battles(retry, target, [1] * (4 - target))
    check(loss["etapas"] == list(range(target + 1)) and loss["resultado"] == 2, "salto após derrota")
    check(retry["etapas"] == list(range(target, 8)) and retry["resultado"] == 1, "retomada")
    for fight in fights:
        i = fight["controle"]["entrada"]
        check(fight["ataques"] and log["controles"][i-2:i] == [[8, 2, 90], [2, 2, 90]], "controle do campo")
    expected = {"1", "3", "4", "8", "9", "10", "255"} | ({"6"} if target else {"2", "5"})
    check(set(screens["retomada.png"]["atores"]) == expected, "personagens da revanche")
    for name in ("premios-continue", "revisita"):
        check(set(screens[name + ".png"]["atores"]) == {"255"}, "personagens após prêmios")
    check(len(saves) == 3, "três reinícios")
    check(loss["controle"]["entrada"] < saves[0]["entrada"] < saves[1]["entrada"]
          < retry["controle"]["entrada"] < saves[2]["entrada"], "ordem dos reinícios")
    for event, (name, loc, xy) in zip(saves, CYCLES):
        raw = read(name + ".sav")
        check(sha256(raw).hexdigest() == event["save"]["save_sha256"], name)
        backup, active = slots(raw)
        check(backup == prev, "slot anterior")
        prev = active
        state = event["depois"]
        check(state == event["antes"] and state["mapa"] == loc and state["xy"] == xy, name)
        finished = name == "premios"
        verify_state(active, state, 18, ORBS if finished else [0] * 6, phase=target)
        if not finished:
            party = active[1][PAYLOAD + 568:]
            for offset in range(0, 600, 100):
                status, hp, maximum = unpack_from("<IxxHH", party, offset + 80)
                check(status == 0 and hp == maximum > 0, "recuperação da equipe")
        for key in ("protagonista", "portos", "viajantes", "reencontros", "porygon", "titas", "resgate"):
            check(state[key] == initial[key], key)
        check([m[:2] for m in state["equipe"]] == [m[:2] for m in initial["equipe"]], "equipe")
        items, *others = initial["bolsos"]
        rewards = [[401, 1], [402, 1], [403, 1]] if finished else []
        check(state["bolsos"] == [items + rewards, *others], "itens indevidos")
    check(log["fim"] == saves[-1]["depois"], "revisita após a conclusão")


class Duplas(TestCase):
    def test_duplas(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                rom = rom_at_layer(ROOT, ed, LAYER)
                base = BUILD["parent"](rom, ed)
                self.assertEqual(BUILD["patch"](base), rom)
                self.assertEqual(BUILD["install"](base, ed), rom)
                with ZipFile(PROOF / f"{ed}.zip") as source:
                    seed = source.read("prisao/dezoito.sav")
                with ZipFile(PROOF / "duplas" / f"{ed}.zip") as z:
                    navio = z.read("depois/luffy/navio.sav")
                    for version, data in (("antes", base), ("depois", rom)):
                        room = json.loads(z.read(f"{version}/sala/resultado.json"))
                        self.assertEqual(room["origem"], sha256(navio).hexdigest())
                        self.assertEqual(room["rom"], sha256(data).hexdigest())
                        screen, = room["etapas"]
                        self.assertEqual(screen["tela"]["xy"], [15, 11])
                        self.assertEqual(screen["galactic"], 1)
                        self.assertEqual({"2", "5"} & set(screen["atores"]),
                                         {"2", "5"} if version == "antes" else set())
                        for target, name in enumerate(("eren", "luffy")):
                            def read(key):
                                return z.read(f"{version}/{name}/{key}")

                            verify(read, ed, target, version == "antes", sha256(data).hexdigest(), seed)

    def test_reject_skipped_loss(self):
        with ZipFile(PROOF / "duplas/Hard.zip") as z:
            steps = json.loads(z.read("depois/luffy/resultado.json"))["etapas"]
            first = next(e for e in steps if "duelo" in e)
            first["rodadas"][1]["resultado"] = 1
            with self.assertRaisesRegex(AssertionError, "resultado da batalha"):
                battles(first, 0, [1, 2])


if __name__ == "__main__":
    main()
