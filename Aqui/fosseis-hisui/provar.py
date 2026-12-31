"""Restaurar os quatro fósseis pelo menu do museu e testar a captura em Seafoam."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Aqui/familias-a-385"))
from capturas import CASES, capture, main, PARTY, GIVE_MON, Bag, show_team, snapshot

ADD = 0x0816869C
ITEMS = ("mane", "husk", "barb", "talon")
SPECIES = (993, 995, 998, 999)


def choose(b, index, photo):
    g = b.run
    b.talk()
    g.press(0, 70, 0)
    b.key(1)
    for _ in range(index):
        g.press(128, wait=21)
    g.photo(photo)


def museum(g, current):
    b = Bag(g)
    g.warp((40, 0), 24, 8)
    g.press(0, 70, 0)
    for i in range(600):
        g.c.write8(PARTY + i, 0)
    g.c.write8(PARTY - 8, 0)
    assert b.native(GIVE_MON, 260, 36, 0) == 0
    b.prepare({0: [(165, 1), (169, 1), (170, 1)]})
    choose(b, 6, "sem-itens")
    b.close()
    g.press(0, 80, 0)
    if current:
        for item in range(686, 690):
            assert b.native(ADD, item, 1)
    before = snapshot(b)
    b.menu("mochila")
    if current:
        for i in range(6):
            b.key(128)
            if i >= 2:
                g.photo(ITEMS[i-2])
    b.close()
    g.press(0, 80, 0)
    choose(b, 10 if current else 6, "lista")
    b.close()
    g.press(0, 80, 0)
    assert snapshot(b) == before
    results = []
    # A última opção desaparece quando se gasta a unidade. No fim, controle com Helix.
    for i in ([3, 2, 1, 0, -1] if current else [-1]):
        start = len(g.inputs)
        original = b.totals()
        index, species, item = (15+i, SPECIES[i], 686+i) if i >= 0 else (0, 138, 165)
        choose(b, 7+i if i >= 0 else 0, f"escolha-{item}")
        b.key(1)
        g.press(0, 160, 0)
        g.photo(f"resultado-{item}")
        assert g.c.read16(0x02001506) == 1 and g.c.read16(0x02001516) == index
        b.close()
        g.press(0, 80, 0)
        after = snapshot(b)
        del original[item]
        assert after["equipe"][-1]["especie"] == species and b.totals() == original
        results.append(dict(inicio=start, fim=len(g.inputs), animacao=False, **after))
    g.walk(32)
    save = g.cold("final")
    g.press(0, 80, 0)
    resumed = snapshot(b)
    assert resumed == after
    show_team(b, "depois")
    return dict(antes=before, usos=results, depois=after, retorno=resumed, save=save, controles=g.inputs)


def inventory(g):
    b = Bag(g)
    b.prepare({})
    before = snapshot(b)
    start = len(g.inputs)
    for i in range(4):
        # Forçar a seleção sem item também precisa falhar fora do menu.
        g.c.write16(0x02001516, 15 + i)
        g.c.write16(0x02001506, 1)
        b.native(0x0817486C)
        assert g.c.read16(0x02001506) == 0 and snapshot(b) == before
    for item in range(686, 690):
        assert b.native(ADD, item, 999)
        assert not b.native(ADD, item, 1)
    after = snapshot(b)
    assert after["mochila"] == [[item, 999] for item in range(686, 690)]
    end = len(g.inputs)
    save = g.cold("final")
    g.press(0, 80, 0)
    resumed = snapshot(b)
    assert resumed == after
    b.menu("estoque")
    return dict(antes=before, usos=[dict(inicio=start, fim=end, animacao=False, **after)],
                depois=after, retorno=resumed, save=save, controles=g.inputs)


def play(g, case):
    if case == "estoque":
        return inventory(g)
    return museum(g, case) if isinstance(case, bool) else capture(g, case)


if __name__ == "__main__":
    if "--base" in sys.argv:
        sys.argv.remove("--base")
        main({"museu": False}, play, __doc__)
    else:
        main({"estoque": "estoque", "museu": True, "seafoam": (*CASES["seafoam"][:3], 215, 2)}, play, __doc__)
