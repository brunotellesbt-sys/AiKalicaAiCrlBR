"""Confere as condições de evolução nas ROMs e os resultados do mGBA no #385."""
from hashlib import sha256
import json
from struct import unpack_from
from unittest import TestCase, main
from zipfile import ZipFile

from condicoes_385 import CASES, FRIENDS, MOVES, TIMED_FRIENDS, TIMED_ITEMS
from evolucoes_385 import Case as CandyCase
from gen1_4_downloads import rom_at_layer
from test_gen1_4_estabilidade_c import PROOF, ROOT, check, slots
from test_gen1_4_evolucoes_385 import LAYER, entries, verify_flash, verify_steps

ARCHIVE = PROOF / "condicoes"


def verify_methods(rom):
    def require(source, target, conditions, level=0, stone=0):
        method = (3 if stone else 1, stone or level, target, conditions)
        check(method in entries(rom, source), f"condições de {source} para {target}")

    for source, target, move in MOVES.values():
        # Mime Jr. também verifica a região antes de escolher a forma.
        require(source, target, [(19, move, 0)] + ([(38, 8, 0)] if source == 439 else []))
    for source, target in FRIENDS.values():
        require(source, target, [(3, 160, 0)])
    for source, target, hour in [*TIMED_FRIENDS.values(), (133, 196, 12), (133, 197, 23)]:
        require(source, target, [(3, 160, 0), (2 if hour == 12 else 1, 3, 0)])
    for source, target, item, hour in TIMED_ITEMS.values():
        require(source, target, [(2 if hour == 12 else 1, 3, 0), (7, item, 0)])
    require(349, 350, [(11, 170, 0)])
    require(265, 266, [(8, 4, 0)], level=7)
    require(265, 268, [(10, 5, 0)], level=7)
    for target, condition in [(106, 4), (237, 5), (107, 6)]:
        require(236, target, [(condition, 0, 0)], level=20)
    require(412, 413, [(0, 254, 0)], level=20)
    require(412, 414, [(0, 0, 0)], level=20)
    require(415, 416, [(0, 254, 0)], level=21)
    require(281, 475, [(0, 0, 0)], stone=220)
    require(361, 478, [(0, 254, 0)], stone=220)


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
        check(setup["amizade"] == case.friendship and observed["amizade"] == case.friendship + 4, "amizade")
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
                verify_methods((ROOT / f"roms/Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes())

    def test_menu_and_continue(self):
        for ed in ("Normal", "Hard"):
            rom = rom_at_layer(ROOT, ed, LAYER)
            digest = sha256(rom).hexdigest()
            with ZipFile(PROOF / f"{ed}.zip") as z:
                seed = z.read("prisao/dezoito.sav")
            prev = slots(seed)[1]
            with ZipFile(ARCHIVE / f"{ed}.zip") as z:
                self.assertEqual({path.split("/")[0] for path in z.namelist()}, set(CASES))
                for name, case in CASES.items():
                    with self.subTest(edition=ed, case=name):
                        log = json.loads(z.read(f"{name}/resultado.json"))
                        self.assertEqual((log["edicao"], log["caso"], log["rom"]), (ed, name, digest))
                        self.assertEqual(log["origem"], sha256(seed).hexdigest())
                        verify_case(case, log)
                        raw = z.read(f"{name}/final.sav")
                        self.assertEqual(sha256(raw).hexdigest(), log["save"]["save_sha256"])
                        verify_flash(raw, prev, rom, log["retorno"])
                        for shot in ("antes", "depois"):
                            png = z.read(f"{name}/{shot}.png")
                            self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
                            self.assertEqual(unpack_from(">II", png, 16), (240, 160))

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
