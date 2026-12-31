"""Audita os combates, a EXP antes da evolução e o resultado salvo no #385."""
from hashlib import sha256
import json
from struct import unpack_from
from unittest import TestCase, main
from zipfile import ZipFile

from experiencia_c_385 import CASES, EVERSTONE, GRASS, METAL_COAT, SEA, TRAINER, TRAINER_FLAG
from gen1_4_downloads import rom_at_layer
from test_gen1_4_estabilidade_c import PAYLOAD, PROOF, ROOT, check, slots
from test_gen1_4_evolucoes_385 import LAYER, ORDER, SPECIES_INFO, entries, verify_flash

ARCHIVE = ROOT / "Aqui/experiencia-c-385"
CONTROL = "controle-doce"


def threshold(rom, species, level):
    curve = rom[SPECIES_INFO + species * 260 + 21]
    return unpack_from("<I", rom, 0xB4D460 + 4 * (101 * curve + level))[0]


def verify_battles(case, log, rom):
    before = log["antes"]
    mon, = before["equipe"]
    check((mon["especie"], mon["nivel"], mon["item"]) ==
          (case.source, case.level, case.held) and case.move in mon["golpes"], "equipe inicial")
    check(not before["vitoria"] and before["mochila"] == ([[1, 1]] if case.ball else []), "partida")
    base = threshold(rom, case.source, case.level)
    limit = threshold(rom, case.source, case.level + 1)
    upper = threshold(rom, case.source, case.level + 2)
    xp = before["exp"]
    check(xp == (base if case.gap is None else limit - case.gap), "EXP inicial")
    battles, inputs = log["usos"], log["controles"]
    check(len(battles) == (2 if case.gap is None and not case.trainer else 1), "total de lutas")
    previous = 0
    for index, battle in enumerate(battles):
        last = index == len(battles) - 1
        start, end = battle["inicio"], battle["fim"]
        check(previous <= start < end <= len(inputs) and battle["resultado"] == 1, "vitória")
        check(battle["treinador"] == (TRAINER if case.trainer else None) and
              bool(battle["flags"] & 8) == battle["vitoria"] == case.trainer, "treinador")
        foes = [m["especie"] for m in battle["adversarios"]]
        check(foes == ([54, 60] if case.trainer else [265]), "adversários")
        turns, gains = battle["turnos"], battle["ganhos"]
        check(len(gains) == len(foes), "ganhos por adversário")
        previous = start
        for foe, gain in zip(foes, gains):
            sequence = [t for t in turns if t["rival"] == foe]
            check(sequence and all(previous < t["entrada"] < gain["entrada"] < end and
                                   t["especie"] == case.source and t["golpe"] == case.move and
                                   t["exp"] == xp and t["nivel"] == case.level + (xp >= limit)
                                   for t in sequence), "turnos antes da evolução")
            check(xp < gain["exp"] < upper and gain["especie"] == case.source, "ganho de EXP")
            xp = gain["exp"]
            check(gain["nivel"] == case.level + (xp >= limit), "nível durante a batalha")
            previous = gain["entrada"]
        check(battle["exp"] == xp and xp >= base, "EXP no retorno")
        if case.trainer and case.gap is not None:
            check((gains[0]["exp"] >= limit) == (case.gap == 1), "momento da subida")
        level_up = last and (case.gap is not None or not case.trainer)
        check((xp >= limit) == level_up, "limite de nível")
        evolves = last and case.target != case.source
        animation = battle["entrada_animacao"]
        check(battle["animacao"] == (evolves or case.cancel) == (animation is not None), "animação")
        if animation is not None:
            check(previous < animation < end, "evolução antes do último ganho")
            check(inputs[animation][0] == (2 if case.cancel else 1), "botão de evolução")
        lead, *extra = battle["equipe"]
        check(lead["pid"] == mon["pid"] and lead["nivel"] == case.level + level_up and
              lead["especie"] == (case.target if last else case.source), "espécie ao voltar ao campo")
        check(lead["item"] == (0 if evolves and case.held == METAL_COAT else case.held), "item equipado")
        shedinja = case.source == 290 and case.ball
        check([m["especie"] for m in extra] == ([292] if shedinja else []), "Shedinja")
        if shedinja:
            check(extra[0]["ps"] == extra[0]["maximo"] == 1, "PS de Shedinja")
        check(battle["mochila"] == ([] if shedinja else before["mochila"]), "Poké Ball")
        previous = end
    check(log["depois"] == log["retorno"] == {k: battle[k] for k in before}, "Continue")


def verify_saved_exp(raw, state, rom, case):
    # Conferência independente da EXP, da posição e da vitória sobre o nadador.
    block = slots(raw)[1][1][PAYLOAD:]
    x, y, group, num = unpack_from("<hhBB", block)
    start = SEA if case.trainer else GRASS
    check((group, num, y) == (*start[:2], start[3]) and
          x in (start[2], start[2] + int(not case.trainer)), "posição na Flash")
    won = block[0x1E30 + TRAINER_FLAG // 8] & (1 << (TRAINER_FLAG % 8))
    check(bool(won) == case.trainer, "vitória na Flash")
    pid, owner = unpack_from("<II", block, 568)
    growth = 568 + 32 + 12 * rom[ORDER + pid % 24]
    exp = (unpack_from("<I", block, growth + 4)[0] ^ pid ^ owner) & 0x1FFFFF
    check(exp == state["exp"], "EXP na Flash")


def verify_candy(log):
    before, after = log["antes"], log["retorno"]
    kadabra, = before["equipe"]
    alakazam, = after["equipe"]
    step, = log["usos"]
    check((kadabra["especie"], kadabra["nivel"], kadabra["item"]) == (64, 35, EVERSTONE) and
          (alakazam["especie"], alakazam["nivel"], alakazam["item"]) == (65, 36, EVERSTONE)
          and kadabra["pid"] == alakazam["pid"], "Kadabra com Everstone")
    check(before["mochila"] == [[1, 1], [102, 1]] and after["mochila"] == [[1, 1]], "Rare Candy")
    check(step["animacao"] and after == log["depois"] == {k: step[k] for k in before}, "Continue do controle")


class Experience(TestCase):
    def test_current_tables(self):
        for ed in ("Normal", "Hard"):
            rom = (ROOT / f"roms/Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes()
            for case in CASES.values():
                if case.source != case.target:
                    cond = [(7, METAL_COAT, 0)] if case.source == 95 else []
                    self.assertIn((1, case.level + 1, case.target, cond), entries(rom, case.source))

    def test_menu_and_continue(self):
        early = (ROOT / "Aqui/provas-ia2-gen1-4/Rustboro-Stone-Hard.sav").read_bytes()
        for ed in ("Normal", "Hard"):
            rom = rom_at_layer(ROOT, ed, LAYER)
            digest = sha256(rom).hexdigest()
            with ZipFile(PROOF / f"{ed}.zip") as z:
                late = z.read("prisao/dezoito.sav")
            with ZipFile(ARCHIVE / f"{ed}.zip") as z:
                self.assertEqual({name.split("/")[0] for name in z.namelist()}, set(CASES) | {CONTROL})
                for name in [*CASES, CONTROL]:
                    with self.subTest(edition=ed, case=name):
                        log = json.loads(z.read(f"{name}/resultado.json"))
                        self.assertEqual((log["edicao"], log["caso"], log["rom"]), (ed, name, digest))
                        seed = late if name == CONTROL or CASES[name].trainer else early
                        self.assertEqual(log["origem"], sha256(seed).hexdigest())
                        raw = z.read(f"{name}/final.sav")
                        self.assertEqual(sha256(raw).hexdigest(), log["save"]["save_sha256"])
                        verify_flash(raw, slots(seed)[1], rom, log["retorno"])
                        shots = ["antes", "depois"]
                        if name == CONTROL:
                            verify_candy(log)
                        else:
                            case = CASES[name]
                            verify_battles(case, log, rom)
                            verify_saved_exp(raw, log["retorno"], rom, case)
                            shots.append("combate")
                            if case.trainer:
                                shots.append("segundo")
                            if len(log["usos"]) > 1:
                                shots.append("combate-2")
                        for shot in shots:
                            png = z.read(f"{name}/{shot}.png")
                            self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
                            self.assertEqual(unpack_from(">II", png, 16), (240, 160))

    def test_bad_evidence(self):
        rom = rom_at_layer(ROOT, "Normal", LAYER)
        with ZipFile(ARCHIVE / "Normal.zip") as z:
            log = json.loads(z.read("kadabra/resultado.json"))
            step = log["usos"][0]
            step["entrada_animacao"] = step["ganhos"][0]["entrada"]
            with self.assertRaisesRegex(AssertionError, "último ganho"):
                verify_battles(CASES["kadabra"], log, rom)
            log["retorno"]["exp"] += 1
            with self.assertRaisesRegex(AssertionError, "EXP na Flash"):
                verify_saved_exp(z.read("kadabra/final.sav"), log["retorno"], rom, CASES["kadabra"])
            log = json.loads(z.read("kadabra-cancelado/resultado.json"))
            log["controles"][log["usos"][0]["entrada_animacao"]][0] = 1
            with self.assertRaisesRegex(AssertionError, "botão"):
                verify_battles(CASES["kadabra-cancelado"], log, rom)


if __name__ == "__main__":
    main()
