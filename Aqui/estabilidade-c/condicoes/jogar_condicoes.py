"""Confere condições especiais de evolução por nível e Dawn Stone no mGBA."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evolucoes"))
from jogar_evolucoes import (
    BAG_INPUT, CANDY, EVOLUTION, EVOLUTION_TASK, GIVE_MON, MAIN, PARTY,
    PARTY_INPUT, Bag, main, show_team, snapshot,
)
from condicoes_385 import CASES

GENDER = 0x081C5315
SET_MON_DATA = 0x081C679D
SET_MOVE = 0x0820E739
SET_CLOCK = 0x082055D9
TIME_OF_DAY = 0x082055C1
PERIOD = 0x030015A4
MOVE_SUMMARY = 0x081E6051


def projected_stats(b):
    # Tyrogue tem base 35 nos dois atributos, sem EV na criação.
    nature = b.c.read32(PARTY) % 25
    values = []
    for index, iv in enumerate(b.pokemon()["iv"][1:3]):
        value = (70 + iv) * 20 // 100 + 5
        delta = int(nature // 5 == index) - int(nature % 5 == index)
        values.append(value * (10 + delta) // 10)
    return values


def matches(b, case):
    if case.gender is not None and b.native(GENDER, PARTY) != case.gender:
        return False
    if case.digit is not None and (b.c.read32(PARTY) >> 16) % 10 != case.digit:
        return False
    if case.stat:
        attack, defense = projected_stats(b)
        return (">" if attack > defense else "<" if attack < defense else "=") == case.stat
    return True


def prepare(b, case):
    # Sortear um integrante que satisfaça o cenário. Sem alterar o PID ou os IVs.
    for _ in range(256):
        for i in range(600):
            b.c.write8(PARTY + i, 0)
        b.c.write8(PARTY - 8, 0)
        assert b.native(GIVE_MON, case.source, case.level, case.held) == 0
        if matches(b, case):
            break
    else:
        raise AssertionError(("sem candidato", case))
    if case.move:
        for slot in range(4):
            b.native(SET_MOVE, 0, case.move if slot == 0 else 0, slot)
    for field, value in ((39, case.friendship), (30, case.beauty)):
        if value is not None:
            temp = 0x0203AEC0 + 640  # espaço temporário em gStringVar4
            b.c.write32(temp, value)
            b.native(SET_MON_DATA, PARTY, field, temp)
    if case.hour:
        b.native(SET_CLOCK, case.hour, 0)
        b.native(TIME_OF_DAY)
    b.prepare({0: [(case.stone or CANDY, 1)], 1: [(1, 1)]})
    b.run.press(0, 60, 0)


def context(b):
    return dict(amizade=b.block(PARTY, 0)[2][9], beleza=b.block(PARTY, 2)[2][7],
                periodo=b.c.read8(PERIOD), ataque=b.c.read16(PARTY + 90),
                defesa=b.c.read16(PARTY + 92))


def play(g, case, prepare_team=prepare, *, keep_new=False):
    b = Bag(g)
    prepare_team(b, case)
    gender = b.native(GENDER, PARTY)
    initial = snapshot(b)
    setup = context(b)
    show_team(b, "antes")
    b.open_bag()
    g.press(0, 45, 0)
    assert b.task(BAG_INPUT)
    b.key(1)
    assert g.c.read16(0x02006BC4) == (case.stone or CANDY)
    b.key(1)
    g.press(0, 50, 0)
    assert b.task(PARTY_INPUT)
    start = len(g.inputs)
    g.press(1, wait=35)
    observed = context(b)
    seen = False
    choices = 0
    selecting = False
    for _ in range(220):
        # Na tela de substituição, evitar apagar o golpe que acabamos de aprender.
        menu = g.c.read32(MAIN) == MOVE_SUMMARY
        if keep_new and menu and not selecting:
            g.press(0, 35, 0)
            g.photo(f"golpe-{choices + 1}")
            for _ in range(choices):
                g.press(128, wait=15)
            choices += 1
        selecting = menu
        if g.c.read32(MAIN) == EVOLUTION and b.task(EVOLUTION_TASK):
            seen = True
        if b.task(BAG_INPUT) or (case.stone and b.task(PARTY_INPUT)):
            break
        g.press(1, wait=35)
    else:
        raise AssertionError(("sem retorno ao menu", case))
    end = len(g.inputs)
    b.close()
    g.press(0, 60, 0)
    after = snapshot(b)
    result = dict(inicio=start, fim=end, animacao=seen, **after)
    save = g.cold("final")
    g.press(0, 80, 0)
    resumed = snapshot(b)
    show_team(b, "depois")
    assert resumed == after
    return dict(antes=initial, sexo=gender, preparo=setup, subida=observed,
                usos=[result], depois=after, retorno=resumed, save=save, controles=g.inputs)


if __name__ == "__main__":
    main(CASES, play, __doc__)
