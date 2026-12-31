"""Confere as condições de evolução nas ROMs e os resultados do mGBA no #385."""
from hashlib import sha256
import json
from runpy import run_path
from struct import unpack_from
from unittest import TestCase, main
from zipfile import ZipFile

from condicoes_385 import CASES, FRIENDS, MOVES, TIMED_FRIENDS, TIMED_ITEMS
from evolucoes_385 import Case as CandyCase
from gen1_4_downloads import rom_at_layer
from locais_385 import CASES as LOCAL_CASES, ENTRANCE, ICE, INTERIOR, WOODS
from test_gen1_4_estabilidade_c import PAYLOAD, PROOF, ROOT, check, slots
from test_gen1_4_evolucoes_385 import LAYER, SPECIES_INFO, entries, verify_flash, verify_steps

ARCHIVE = PROOF / "condicoes"
LOCAL_ARCHIVE = ROOT / "Aqui/evolucoes-a-385"


def verify_methods(rom):
    def require(source, target, conditions, level=0, stone=0):
        method = (3 if stone else 1, stone or level, target, conditions)
        check(method in entries(rom, source), f"condições de {source} para {target}")

    for source, target, move in MOVES.values():
        # Mime Jr. também verifica a região antes de escolher a forma.
        require(source, target, [(19, move, 0)] + ([(38, 8, 0)] if source == 439 else []))
    for source, target in FRIENDS.values():
        require(source, target, [(3, 160, 0)])
    for source, target, hour in TIMED_FRIENDS.values():
        require(source, target, [(3, 160, 0), (2 if hour == 12 else 1, 3, 0)])
    for source, target, item, hour in TIMED_ITEMS.values():
        require(source, target, [(2 if hour == 12 else 1, 3, 0), (7, item, 0)])
    check(list(entries(rom, 349)) == [(1, 30, 350, [(7, 234, 0)])],
          "Feebas exige apenas nível 30 e Prism Scale equipada")
    require(265, 266, [(8, 4, 0)], level=7)
    require(265, 268, [(10, 5, 0)], level=7)
    for target, condition in [(106, 4), (237, 5), (107, 6)]:
        require(236, target, [(condition, 0, 0)], level=20)
    require(412, 413, [(0, 254, 0)], level=20)
    require(412, 414, [(0, 0, 0)], level=20)
    require(415, 416, [(0, 254, 0)], level=21)
    require(281, 475, [(0, 0, 0)], stone=220)
    require(361, 478, [(0, 254, 0)], stone=220)


def verify_local_methods(rom):
    # Evoluções por pedra e por local entre as 493 espécies, inclusive a Dawn Stone do #394.
    stones = []
    sites = []
    for species in range(1, 494):
        if not unpack_from("<I", rom, SPECIES_INFO + 260 * species + 160)[0]:
            continue
        for mode, item, target, conditions in entries(rom, species):
            if target > 493:
                continue
            if mode == 3 and 211 <= item <= 220:
                stones.append((species, item, target, conditions))
            if any(kind in (17, 18) for kind, *_ in conditions):
                sites.append((species, mode, item, target, conditions))

    expected = []
    for case in list(CASES.values()) + [case for case, _ in LOCAL_CASES.values()]:
        if not case.stone or case.target == case.source:
            continue
        conditions = []
        if case.source in (25, 102):
            conditions = [(38, 7, 0)]  # fora de Alola
        elif case.gender is not None:
            conditions = [(0, case.gender, 0)]
        expected.append((case.source, case.stone, case.target, conditions))
    expected.extend([(133, 220, 196, []), (133, 219, 197, [])])
    check(len(expected) == 33 and sorted(stones) == sorted(expected), "tabela de pedras")
    check(sorted(sites) == [
        (82, 1, 0, 462, [(18, 62, 0)]),
        (299, 1, 0, 476, [(18, 62, 0)]),
    ], "evoluções por local")
    eevee = [row for row in entries(rom, 133) if row[2] in (700, 196, 197, 470, 471)]
    check(eevee == [
        (3, 218, 700, []),
        (3, 220, 196, []),
        (3, 219, 197, []),
        (3, 214, 470, []),
        (3, 215, 471, []),
    ], "pedras de Eevee")
    headers = run_path(str(ROOT / "Aqui/alerta-visual-234/ia1/grupos.py"))["map_headers"]
    sections = {(g, n): rom[h + 20] for g, n, h in headers(rom)}
    check({key for key, section in sections.items() if section == 62} ==
          {ENTRANCE.position[:2], INTERIOR.position[:2]}, "área de New Mauville")
    check(sections[ICE.start[:2]] == sections[ICE.position[:2]] and
          sections[WOODS.start[:2]] != sections[WOODS.position[:2]], "áreas de Eevee")


def verify_location(site, log, raw):
    def position(shot):
        return (*shot["grupo_numero"], *shot["xy"])

    before, at, back = (log[k] for k in ("partida", "local", "volta"))
    check(position(before) == site.start and position(at) == position(back) == site.position,
          "posição no mapa")
    buttons = log["controles"][before["entrada"]:at["entrada"]]
    check([key for key, *_ in buttons if key] == ([site.direction] if site.direction else []),
          "passagem até o local")
    check(at["entrada"] < log["usos"][0]["inicio"] < back["entrada"] == len(log["controles"]),
          "ordem da evolução")
    save = log["save"]
    x, y, group, number = unpack_from("<HHBB", slots(raw)[1][1], PAYLOAD)
    check((group, number, x, y) == site.position ==
          (*save["grupo_numero"], *save["depois_continue"]), "local na Flash")


def verify_stone(case, log):
    before = log["antes"]
    mon, = before["equipe"]
    check((mon["especie"], mon["nivel"], mon["item"]) == (case.source, case.level, 0), "equipe inicial")
    check(before["mochila"] == [[1, 1], [case.stone, 1]], "pedra inicial")
    step, = log["usos"]
    check(0 <= step["inicio"] < step["fim"] <= len(log["controles"]) and
          log["controles"][step["inicio"]][0] == 1, "confirmação da pedra")
    evolved = case.source != case.target
    lead, = step["equipe"]
    check((lead["especie"], lead["nivel"], lead["pid"], lead["item"]) ==
          (case.target, case.level, mon["pid"], 0) and step["animacao"] == evolved, "destino da pedra")
    check(step["mochila"] == ([[1, 1]] if evolved else before["mochila"]), "consumo da pedra")
    if not evolved:
        check(lead == mon, "pedra incompatível alterou o Pokémon")
    check(log["retorno"] == log["depois"] == {k: step[k] for k in ("equipe", "mochila")}, "Continue")


def verify_case(case, log):
    if case.stone:
        verify_stone(case, log)
    else:
        verify_steps(CandyCase(case.source, case.level, case.target, case.held), log)
    mon = log["antes"]["equipe"][0]
    setup, observed = log["preparo"], log["subida"]
    if case.move:
        check(mon["golpes"] == [case.move, 0, 0, 0] and
              case.move in log["retorno"]["equipe"][0]["golpes"], "golpe conhecido")
    if case.friendship is not None:
        gain = 0 if case.stone else (3 if case.friendship >= 200 else 4)
        check(setup["amizade"] == case.friendship and observed["amizade"] == case.friendship + gain, "amizade")
    if case.beauty is not None:
        check(setup["beleza"] == observed["beleza"] == case.beauty, "beleza")
    if case.hour:
        check(setup["periodo"] == observed["periodo"] == (1 if case.hour == 12 else 3), "período")
    if case.gender is not None:
        check(log["sexo"] == case.gender, "sexo")
    if case.digit is not None:
        check((mon["pid"] >> 16) % 10 == case.digit, "personalidade")
    if case.stat:
        attack, defense = observed["ataque"], observed["defesa"]
        check((">" if attack > defense else "<" if attack < defense else "=") == case.stat, "Ataque e Defesa")


class Conditions(TestCase):
    def test_tables(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                rom = (ROOT / f"roms/Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes()
                verify_methods(rom)
                verify_local_methods(rom)

    def test_menu_and_continue(self):
        # Só o arquivo histórico do #394 registra Milotic por beleza.
        original = dict(CASES)
        original["feebas-170"] = original["feebas-170"]._replace(target=350)
        self.check_archive(ARCHIVE, {name: (case, None) for name, case in original.items()})

    def test_sites_and_stones(self):
        self.check_archive(LOCAL_ARCHIVE, LOCAL_CASES)

    def check_archive(self, archive, scenarios):
        for ed in ("Normal", "Hard"):
            layer = "gen1-4-pedras-385" if archive == LOCAL_ARCHIVE else LAYER
            rom = rom_at_layer(ROOT, ed, layer)
            digest = sha256(rom).hexdigest()
            with ZipFile(PROOF / f"{ed}.zip") as z:
                seed = z.read("prisao/dezoito.sav")
            prev = slots(seed)[1]
            with ZipFile(archive / f"{ed}.zip") as z:
                self.assertEqual({path.split("/")[0] for path in z.namelist()}, set(scenarios))
                for name, (case, site) in scenarios.items():
                    with self.subTest(edition=ed, case=name):
                        log = json.loads(z.read(f"{name}/resultado.json"))
                        self.assertEqual((log["edicao"], log["caso"], log["rom"]), (ed, name, digest))
                        self.assertEqual(log["origem"], sha256(seed).hexdigest())
                        verify_case(case, log)
                        raw = z.read(f"{name}/final.sav")
                        self.assertEqual(sha256(raw).hexdigest(), log["save"]["save_sha256"])
                        verify_flash(raw, prev, rom, log["retorno"])
                        shots = ["antes", "depois"]
                        if site is not None:
                            verify_location(site, log, raw)
                            shots.extend(["partida", "local", "volta"])
                        for shot in shots:
                            png = z.read(f"{name}/{shot}.png")
                            self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
                            self.assertEqual(unpack_from(">II", png, 16), (240, 160))

    def test_reject_wrong_location_or_stone(self):
        with ZipFile(LOCAL_ARCHIVE / "Normal.zip") as z:
            log = json.loads(z.read("gelo/resultado.json"))
            raw = z.read("gelo/final.sav")
            log["local"]["grupo_numero"] = [24, 49]
            with self.assertRaisesRegex(AssertionError, "posição no mapa"):
                verify_location(ICE, log, raw)
            log["local"]["grupo_numero"] = [24, 83]
            with self.assertRaisesRegex(AssertionError, "local na Flash"):
                verify_location(ICE, log, z.read("gelo-fora/final.sav"))
            log["controles"][log["partida"]["entrada"]][0] = 0
            with self.assertRaisesRegex(AssertionError, "passagem"):
                verify_location(ICE, log, raw)
            log = json.loads(z.read("incompativel-211/resultado.json"))
            log["usos"][0]["equipe"][0]["ps"] -= 1
            with self.assertRaisesRegex(AssertionError, "pedra incompatível"):
                verify_case(LOCAL_CASES["incompativel-211"][0], log)
            log = json.loads(z.read("leafeon/resultado.json"))
            log["usos"][0]["mochila"].append([214, 1])
            with self.assertRaisesRegex(AssertionError, "consumo da pedra"):
                verify_case(LOCAL_CASES["leafeon"][0], log)

    def test_reject_inconsistent_evidence(self):
        with ZipFile(ARCHIVE / "Normal.zip") as z:
            for name, field, value, error in [
                ("eevee-dia", "periodo", 3, "período"),
                ("pichu-160", "amizade", 159, "amizade"),
                ("feebas-169", "beleza", 170, "beleza"),
            ]:
                log = json.loads(z.read(f"{name}/resultado.json"))
                log["subida"][field] = value
                with self.assertRaisesRegex(AssertionError, error):
                    verify_case(CASES[name], log)
            log = json.loads(z.read("aipom/resultado.json"))
            log["antes"]["equipe"][0]["golpes"][0] = 33
            with self.assertRaisesRegex(AssertionError, "golpe conhecido"):
                verify_case(CASES["aipom"], log)
            log = json.loads(z.read("kirlia-femea/resultado.json"))
            log["usos"][0]["mochila"].pop()
            with self.assertRaisesRegex(AssertionError, "consumo da pedra"):
                verify_case(CASES["kirlia-femea"], log)


if __name__ == "__main__":
    main()
