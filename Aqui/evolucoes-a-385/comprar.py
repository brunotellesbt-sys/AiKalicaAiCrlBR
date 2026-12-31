"""Compra a Prism Scale em Pewter, equipa no Feebas e chega ao nível 30 pelo menu."""
from provar_locais import main
from jogar_condicoes import BAG_INPUT, CANDY, PARTY_INPUT, Bag, prepare, show_team, snapshot
from jogar_evolucoes import use
from locais_385 import Case
from test_counter import MART

PRISM_SCALE = 234


def buy_and_evolve(g, case):
    b = Bag(g)
    g.warp((40, 5), 4, 6)
    g.press(0, 80, 0)
    prepare(b, case)
    assert b.quantity(PRISM_SCALE) == 0
    before = snapshot(b)
    cash = b.balance()
    vendor = g.photo("vendedor")
    b.talk()
    b.until(0x08213D29)
    count = b.c.read16(MART + 12)
    stock = b.c.read32(MART + 8)
    items = [b.c.read16(stock + 2*i) for i in range(count)]
    b.key(128, items.index(PRISM_SCALE))
    g.photo("escama")
    for _ in range(12):
        if b.quantity(PRISM_SCALE):
            break
        b.key(1)
    assert b.balance() == cash - 3000 and b.quantity(PRISM_SCALE) == 1
    b.close()
    g.press(0, 60, 0)
    bought = snapshot(b)
    b.menu("mochila")
    b.key(128)
    b.key(1)
    assert b.c.read16(0x02006BC4) == PRISM_SCALE
    b.key(16)  # GIVE
    b.key(1)
    g.press(0, 80, 0)
    assert b.task(PARTY_INPUT)
    b.key(1)
    g.press(0, 80, 0)
    g.photo("equipada")
    b.key(1)
    g.press(0, 80, 0)
    held = snapshot(b)
    assert held["equipe"][0]["item"] == PRISM_SCALE and b.task(BAG_INPUT)
    b.key(64)
    b.key(1)
    assert b.c.read16(0x02006BC4) == CANDY
    b.key(1)
    g.press(0, 50, 0)
    result = use(b, True)
    b.close()
    g.press(0, 60, 0)
    after = snapshot(b)
    assert after["equipe"][0]["especie"] == case.target
    # Os botões de Continue poderiam falar de novo com o vendedor.
    g.walk(32)
    save = g.cold("final")
    g.press(0, 80, 0)
    resumed = snapshot(b)
    show_team(b, "depois")
    assert after == resumed
    return dict(antes=before, vendedor=vendor, saldo=[cash, b.balance()], compra=bought,
                equipada=held, usos=[result], depois=after, retorno=resumed,
                save=save, controles=g.inputs)


if __name__ == "__main__":
    main({"pewter": Case(349, 350, level=29)}, buy_and_evolve, __doc__)
