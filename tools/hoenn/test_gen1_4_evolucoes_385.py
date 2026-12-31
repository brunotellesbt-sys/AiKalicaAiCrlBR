"""Evoluções da Gen 1–4. Confere a ROM atual e as provas de menu do #385."""
from hashlib import sha256
import json
from struct import iter_unpack, unpack_from
from unittest import TestCase, main
from zipfile import ZipFile

from evolucoes_385 import CASES, HELD, TRADES
from gen1_4_downloads import rom_at_layer
from test_gen1_4_estabilidade_c import PAYLOAD, POCKETS, PROOF, ROOT, check, slots

ARCHIVE = PROOF / "evolucoes"
LAYER = "gen1-4-duplas-galactic"
SPECIES_INFO = 0xAAF110
ORDER = 0xAAEE30


def entries(rom, species):
    """Lê os métodos e as condições de cada destino em gSpeciesInfo."""
    pos = unpack_from("<I", rom, SPECIES_INFO + 260 * species + 160)[0] - 0x08000000
    check(0 <= pos < len(rom), "ponteiro de evoluções")
    for i in range(16):
        mode, arg, target, ptr = unpack_from("<HHHxxI", rom, pos + 12 * i)
        if mode == 0xFFFF:
            return
        conditions = []
        if ptr:
            check(0x08000000 <= ptr < 0x08000000 + len(rom), "ponteiro de condições")
            for j in range(16):
                condition = unpack_from("<HHI", rom, ptr - 0x08000000 + 8 * j)
                if condition[0] == 39:
                    break
                conditions.append(condition)
            else:
                raise AssertionError("condições sem fim")
        yield mode, arg, target, conditions
    raise AssertionError("evoluções sem fim")


def verify_methods(rom):
    for species, target in TRADES.values():
        check(list(entries(rom, species)) == [(1, 36, target, [])], f"nível 36 de {species}")
    for species, target, item in HELD.values():
        methods = list(entries(rom, species))
        check((1, 30, target, [(7, item, 0)]) in methods, f"item de {species} para {target}")
        check(not any(mode == 3 and dest == target for mode, _, dest, _ in methods),
              f"atalho por uso direto em {species}")
    check(list(entries(rom, 458)) == [(1, 0, 226, [(16, 223, 0)])], "Remoraid na equipe")
    check(list(entries(rom, 290)) == [(1, 20, 291, []), (4, 291, 292, [(36, 1, 1)])],
          "Ninjask e Shedinja")


def verify_flash(raw, prev, rom, state):
    backup, (_, data) = slots(raw)
    check(backup == prev, "slot anterior")
    block = data[PAYLOAD:]
    check(block[564] == len(state["equipe"]), "tamanho da equipe")
    for i, mon in enumerate(state["equipe"]):
        record = block[568 + 100*i:668 + 100*i]
        pid, owner = unpack_from("<II", record)
        clear = b"".join((word ^ pid ^ owner).to_bytes(4, "little")
                         for word, in iter_unpack("<I", record[32:80]))
        check(sum(unpack_from("<24H", clear)) % 65536 == unpack_from("<H", record, 28)[0], "checksum do Pokémon")
        growth = 12 * rom[ORDER + pid % 24]
        species, held = unpack_from("<HH", clear, growth)
        check((species & 2047, held & 1023, pid, record[84]) ==
              (mon["especie"], mon["item"], mon["pid"], mon["nivel"]), "identidade do Pokémon")
        check(unpack_from("<HH", record, 86) == (mon["ps"], mon["maximo"]), "PS na Flash")
        check(sha256(record).hexdigest() == mon["sha256"], "registro do Pokémon")
    key = unpack_from("<H", data, 0xB4)[0]
    bag = sorted([item, count ^ key] for start, n in POCKETS
                 for item, count in iter_unpack("<HH", block[start:start + n*4]) if item)
    check(bag == state["mochila"], "mochila na Flash")


def verify_steps(case, log):
    team = log["antes"]["equipe"]
    check([m["especie"] for m in team] == [case.source, *case.partners], "equipe inicial")
    check((team[0]["nivel"], team[0]["item"]) == (case.level, case.held), "nível ou item inicial")
    check(log["antes"]["mochila"] == [[case.ball, 1], [102, case.candies]], "inventário inicial")
    check(len(log["usos"]) == case.candies, "número de usos")
    for n, step in enumerate(log["usos"], 1):
        last = n == case.candies
        evolve = last and case.target != case.source
        extra = last and case.shedinja
        party = step["equipe"]
        lead = party[0]
        check(0 <= step["inicio"] < step["fim"] <= len(log["controles"]) and
              log["controles"][step["inicio"]][0] == 1, "confirmação no menu")
        check(lead["pid"] == team[0]["pid"] and lead["nivel"] == case.level + n, "subida de nível")
        check(lead["especie"] == (case.target if last else case.source) and
              step["animacao"] == evolve, "espécie ou animação fora da hora")
        check(lead["item"] == (0 if evolve else case.held), "consumo do item equipado")
        check(party[1:len(team)] == team[1:] and len(party) == len(team) + extra, "demais integrantes")
        if extra:
            other = party[-1]
            check((other["especie"], other["nivel"], other["ps"], other["maximo"], other["item"]) ==
                  (292, 20, 1, 1, 0), "Shedinja")
        expected = [] if extra else [[case.ball, 1]]
        if not last:
            expected.append([102, case.candies - n])
        check(step["mochila"] == expected, "consumo de Rare Candy ou Poké Ball")
    check(log["retorno"] == log["depois"] == {k: step[k] for k in ("equipe", "mochila")}, "Continue")


class Evolutions(TestCase):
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
                for name, case in CASES.items():
                    with self.subTest(edition=ed, case=name):
                        log = json.loads(z.read(name + "/resultado.json"))
                        self.assertEqual((log["edicao"], log["caso"], log["rom"]), (ed, name, digest))
                        self.assertEqual(log["origem"], sha256(seed).hexdigest())
                        verify_steps(case, log)
                        raw = z.read(name + "/final.sav")
                        self.assertEqual(sha256(raw).hexdigest(), log["save"]["save_sha256"])
                        verify_flash(raw, prev, rom, log["retorno"])
                        for shot in (["antes", "depois", "limite"] if case.candies == 2 else ["antes", "depois"]):
                            png = z.read(f"{name}/{shot}.png")
                            self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
                            self.assertEqual(unpack_from(">II", png, 16), (240, 160))

    def test_reject_inconsistent_evidence(self):
        with ZipFile(ARCHIVE / "Normal.zip") as z:
            log = json.loads(z.read("nincada/resultado.json"))
            log["usos"][-1]["mochila"] = [[1, 1]]
            with self.assertRaisesRegex(AssertionError, "Poké Ball"):
                verify_steps(CASES["nincada"], log)
            log = json.loads(z.read("clamperl-tooth/resultado.json"))
            log["usos"][0]["equipe"][0]["item"] = 0
            with self.assertRaisesRegex(AssertionError, "item equipado"):
                verify_steps(CASES["clamperl-tooth"], log)


if __name__ == "__main__":
    main()
