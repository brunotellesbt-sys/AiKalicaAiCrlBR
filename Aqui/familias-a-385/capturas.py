"""Andar até um encontro selvagem, capturar e conferir o Pokémon após Continue."""
from pathlib import Path
from struct import pack
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Aqui/experiencia-c-385"))
from jogar_experiencia import (
    BATTLE, BATTLE_MENU, CONTROLLER, FLAGS, GIVE_MON, MAIN, OUTCOME, PARTY,
    Bag, roster, seed_rng, show_team, snapshot,
)
from jogar_evolucoes import main
sys.path.insert(0, str(ROOT / "tools/stability"))
from habitats_385 import set_phase

BAG = 0x02006BA4
CASES = {
    "rota-111": ((0, 26), 8, 108, 1405, 2),
    "labirinto": ((37, 51), 36, 10, 986, 8),
    "seafoam": ((35, 83), 18, 11, 999, 2),
}


def capture(g, case):
    place, x, y, target, delay = case
    b, c = Bag(g), g.c
    seed_rng(c)
    for i in range(600):
        c.write8(PARTY + i, 0)
    c.write8(PARTY - 8, 0)
    assert b.native(GIVE_MON, 260, 40, 0) == 0
    b.prepare({1: [(4, 1)]})
    # Transição para as cavernas de Kanto precisa de mais tempo que o warp de Hoenn.
    ctx = 0x030017D0
    script = bytes([0x39, *place, 255]) + pack("<HH", x, y) + bytes([0x27, 2])
    c.write32(ctx, 0x100)
    for i, value in enumerate(script):
        c.write8(ctx + 16 + i, value)
    c.write32(ctx + 8, ctx + 16)
    c.write8(ctx - 4, 1)
    c.write8(ctx - 3, 0)
    g.press(0, 490, 0)
    assert g.unlocked()
    set_phase(c, 0)
    c.write16(c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 0)
    g.press(0, 60, 0)
    assert g.location() == place and g.position() == (x, y)
    surf = bool(c.read8(0x02001560) & 8)
    print(place, surf, g.position(), flush=True)
    assert surf == (place != (35, 83))
    before = snapshot(b)
    g.photo("antes")
    seed_rng(c)
    start = len(g.inputs)
    g.press(0, delay, 0)
    for _ in range(240):
        if c.read32(MAIN) == BATTLE:
            break
        if g.unlocked():
            u, v = g.position()
            assert u == x and v in (y, y+1), (u, v)
            g.press(128 if v == y else 64, 7, 29)
        else:
            g.press(0, 42, 0)
    else:
        raise AssertionError("Sem encontro")
    for _ in range(120):
        if c.read32(CONTROLLER) == BATTLE_MENU:
            break
        g.press(1, wait=21)
    else:
        raise AssertionError("Sem menu")
    enemy, = roster(c, True)
    flags = c.read32(FLAGS)
    print("encontro", place, delay, enemy, flush=True)
    g.photo("encontro")
    assert not flags & 8 and enemy["especie"] == c.read16(0x02000460) == target
    g.press(16, wait=15)
    g.press(1, wait=200)
    for _ in range(6):
        if c.read8(BAG + 5) == 1:
            break
        g.press(16, wait=150)
    assert c.read8(BAG + 5) == 1
    g.press(1, wait=110)
    assert c.read16(0x02006BC4) == 4
    g.photo("bola")
    g.press(1, wait=760)
    for _ in range(80):
        if g.unlocked():
            break
        g.press(2, wait=45)
    assert g.unlocked() and c.read8(OUTCOME) == 7
    after = snapshot(b)
    assert after["equipe"][1]["especie"] == target and not after["mochila"]
    end = len(g.inputs)
    save = g.cold("final")
    g.press(0, 80, 0)
    resumed = snapshot(b)
    show_team(b, "depois")
    assert resumed == after
    return dict(antes=before, mapa=place, xy=[x, y], surf=surf, flags=flags, encontro=enemy,
                usos=[dict(inicio=start, fim=end, animacao=False, **after)],
                depois=after, retorno=resumed, save=save, controles=g.inputs)


if __name__ == "__main__":
    main(CASES, capture, __doc__)
