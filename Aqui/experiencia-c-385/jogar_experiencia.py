"""Ganha EXP em batalhas no mGBA, observa a evolução e reabre o SAVE."""
import argparse
import ctypes
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Aqui/estabilidade-c/evolucoes"))
from jogar_evolucoes import (
    EVOLUTION, EVOLUTION_TASK, GIVE_MON, MAIN, PARTY, Bag, play as use_candy, record, show_team, snapshot,
)
from jornada import ACTIVE, BATTLE, BATTLE_MENU, MOVES_MENU, roster
from evolucoes_385 import Case as CandyCase
from experiencia_c_385 import CASES, EVERSTONE, GRASS, SEA, TRAINER, TRAINER_FLAG

SET_MON_DATA = 0x081C679D
EXP_TABLES = 0x08B4D460
SPECIES_INFO = 0x08AAF110
CONTROLLER = 0x030024FC
OUTCOME = 0x02000148
FLAGS = 0x020000C8


def experience(b):
    # O jogo armazena outros campos nos 11 bits superiores.
    return int.from_bytes(b.block(PARTY, 0)[2][4:8], "little") & 0x1FFFFF


def state(b):
    return dict(**snapshot(b), exp=experience(b), vitoria=b.run.flag(TRAINER_FLAG))


def seed_rng(c):
    # Mesmo estado inicial utilizado pelo monitor de estabilidade do projeto.
    for i, value in enumerate((0x12345678, 0xA49F8935, 0x1367ABAB, 0xBEF50135)):
        c.write32(0x03006C78 + 4 * i, value)


def prepare(b, case):
    g, c = b.run, b.c
    seed_rng(c)
    for i in range(600):
        c.write8(PARTY + i, 0)
    c.write8(PARTY - 8, 0)
    assert b.native(GIVE_MON, case.source, case.level, case.held) == 0
    b.prepare({1: [(1, 1)]} if case.ball else {})
    if case.gap is not None:
        curve = c.read8(SPECIES_INFO + case.source * 260 + 21)
        threshold = c.read32(EXP_TABLES + 4 * (101 * curve + case.level + 1))
        temp = 0x0203AEC0 + 640  # gStringVar4
        c.write32(temp, threshold - case.gap)
        b.native(SET_MON_DATA, PARTY, 32, temp)
    group, num, x, y = SEA if case.trainer else GRASS
    g.warp((group, num), x, y)
    c.write16(c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 500 if case.trainer else 0)
    g.press(0, 60, 0)
    show_team(b, "antes")
    seed_rng(c)
    # A partir daqui, só comandos do jogador.
    if not case.trainer:
        g.press(0, 1, 0)


def encounter(g, case):
    if case.trainer:
        g.press(128, 12, 25)
    for _ in range(240):
        if g.c.read32(MAIN) == BATTLE:
            break
        if case.trainer:
            g.press(1, wait=30)
        elif g.unlocked():
            x, y = g.position()
            assert x in (GRASS[2], GRASS[2] + 1) and y == GRASS[3]
            g.press(16 if x == GRASS[2] else 32, 12, 21)
        else:
            g.press(0, 42, 0)
    else:
        raise AssertionError("sem encontro")
    for _ in range(120):
        if g.c.read32(CONTROLLER) == BATTLE_MENU:
            return
        g.press(1, wait=21)
    raise AssertionError("sem menu da batalha")


def attack(g, move):
    c = g.c
    slots = [c.read16(ACTIVE + 12 + i * 2) for i in range(4)]
    slot = slots.index(move)
    assert c.read8(ACTIVE + 37 + slot)
    diff = slot ^ c.read8(0x02000364)
    if diff & 1:
        g.press(16 if slot & 1 else 32, wait=9)
    if diff & 2:
        g.press(128 if slot & 2 else 64, wait=9)
    assert c.read8(0x02000364) == slot
    g.press(1, wait=31)


def fight(b, case, attempt):
    g, c = b.run, b.c
    start = len(g.inputs)
    encounter(g, case)
    flags = c.read32(FLAGS)
    trainer = c.read16(0x0200081A) if flags & 8 else None
    assert trainer == (TRAINER if case.trainer else None)
    foes = roster(c, True)
    g.photo("combate" if attempt == 1 else f"combate-{attempt}")
    turns, gains = [], []
    last_exp = experience(b)
    animation = None
    for _ in range(360):
        callback = c.read32(MAIN)
        if g.unlocked():
            break
        if callback == BATTLE:
            current = experience(b)
            if current != last_exp:
                gains.append(dict(entrada=len(g.inputs), exp=current, nivel=c.read8(PARTY + 84),
                                  especie=roster(c)[0]["especie"]))
                last_exp = current
            if c.read32(CONTROLLER) == MOVES_MENU:
                foe = c.read16(ACTIVE + 140)
                if turns and foe != turns[-1]["rival"]:
                    g.photo("segundo")
                turns.append(dict(entrada=len(g.inputs), rival=foe, especie=c.read16(ACTIVE),
                                  nivel=c.read8(PARTY + 84), exp=current, golpe=case.move))
                attack(g, case.move)
                continue
        if callback == EVOLUTION and b.task(EVOLUTION_TASK):
            assert c.read8(OUTCOME) == 1
            if animation is None:
                animation = len(g.inputs)
            if case.cancel:
                g.press(2, wait=31)
                continue
        g.press(1, wait=31)
    else:
        raise AssertionError("sem retorno ao campo")
    assert c.read8(OUTCOME) == 1 and turns and gains, (turns, gains, c.read8(OUTCOME))
    end = len(g.inputs)
    g.press(0, 80, 0)
    if case.trainer:
        assert g.flag(TRAINER_FLAG)
        # Voltar uma casa para não interagir com o nadador ao confirmar Continue.
        g.press(64, 12, 100)
        assert g.position() == SEA[2:]
    after = state(b)
    return dict(inicio=start, fim=end, treinador=trainer, flags=flags, adversarios=foes,
                turnos=turns, ganhos=gains, animacao=animation is not None, entrada_animacao=animation,
                resultado=c.read8(OUTCOME), **after)


def play(g, case):
    b = Bag(g)
    prepare(b, case)
    before = state(b)
    results = []
    for attempt in range(1, 11):
        results.append(fight(b, case, attempt))
        if case.trainer or case.gap is not None or b.c.read8(PARTY + 84) > case.level:
            break
    else:
        raise AssertionError("sem subida de nível")
    after = state(b)
    save = g.cold("final")
    g.press(0, 80, 0)
    resumed = state(b)
    assert resumed == after
    show_team(b, "depois")
    return dict(antes=before, usos=results, depois=after, retorno=resumed, save=save, controles=g.inputs)


def main():
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edicao", choices=["Normal", "Hard"])
    parser.add_argument("ponte", type=Path)
    parser.add_argument("saida", type=Path)
    parser.add_argument("--roms", type=Path, default=ROOT / "roms")
    control = "controle-doce"
    parser.add_argument("--caso", choices=[*CASES, control], action="append")
    args = parser.parse_args()
    ed = args.edicao
    lib = ctypes.CDLL(str(args.ponte.resolve()))
    lib.read32.restype = ctypes.c_uint32
    lib.image.restype = ctypes.c_void_p
    rom = (args.roms / f"Pokemon-Journey-Gen1-4-{ed}.gba").resolve(strict=True)
    early = (ROOT / "Aqui/provas-ia2-gen1-4/Rustboro-Stone-Hard.sav").read_bytes()
    with ZipFile(ROOT / f"Aqui/estabilidade-c/{ed}.zip") as z:
        late = z.read("prisao/dezoito.sav")
    dest = args.saida.resolve() / ed
    for name in args.caso or [*CASES, control]:
        if name == control:
            record(lib, rom, ed, late, name, dest / name, CandyCase(64, 35, 65, held=EVERSTONE), use_candy)
            continue
        case = CASES[name]
        seed = late if case.trainer else early
        record(lib, rom, ed, seed, name, dest / name, case, play)
    if not args.caso:
        with ZipFile(dest.with_suffix(".zip"), "x", ZIP_DEFLATED) as z:
            for path in sorted(dest.glob("*/*")):
                z.write(path, path.relative_to(dest))


if __name__ == "__main__":
    main()
