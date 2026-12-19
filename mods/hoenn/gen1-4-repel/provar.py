from pathlib import Path
import ctypes, sys, json
from zipfile import ZipFile
from runpy import run_path
from hashlib import sha256

ROOT = Path(__file__).resolve().parents[3]
margens = run_path(str(ROOT / "Aqui/ia6-kanto/margens/campo.py"))
Regional, FIELD = margens["Regional"], margens["FIELD"]
sys.path.insert(0, str(ROOT / "mods/hoenn/gen1-4-dewford-ivs"))
from test_services import Services
from test_counter import BAG, MART

c = ctypes.CDLL(str(Path(sys.argv[1]).resolve()))
c.image.restype = ctypes.c_void_p
c.read32.restype = ctypes.c_uint32
ed = sys.argv[3]
folder = Path(sys.argv[4]).resolve() / ed
folder.mkdir(exist_ok=True, parents=True)
rom = Path(sys.argv[2]).resolve() / f"Pokemon-Journey-Gen1-4-{ed}.gba"
seed = folder / "inicio.sav"
with ZipFile(ROOT / "Aqui/alerta-visual-234/ia1/abertura/aberturas.zip") as z:
    seed.write_bytes(z.read(ed + "/2/RED/jogo.sav"))


def boot(src=seed):
    g = Regional(c, rom, src, folder, FIELD)
    g.output, g.inputs, g.steps, g.meta = folder, [], [], {}
    g.fast_text()
    return g, Services(g)


def shop(room, x):
    g.warp(room, x, 3)
    c.frames(130, 0)
    g.press(32, 2, 16)
    for i in range(6):
        s.key(1)
        if s.task(0x08213D29):
            break
    c.frames(100, 0)
    g.photo("mercado-" + str(room[0]))
    count = c.read16(MART + 12)
    b = c.read32(MART + 8)
    stock = [c.read16(b + 2 * i) for i in range(min(count, 40))]
    print(room, count, stock, flush=True)
    return stock


def use(item):
    s.open_bag()
    for _ in range(6):
        if c.read8(BAG + 5) == 0:
            break
        s.key(16)
    target = next(i for i, (n, q) in enumerate(s.slots(0)) if n == item and q)
    current = c.read16(BAG + 8) + c.read16(BAG + 18)
    delta = target - current
    s.key(128 if delta >= 0 else 64, abs(delta))
    s.key(1)
    assert c.read16(0x02006BC4) == item, (item, c.read16(0x02006BC4), target, current)
    s.key(1)
    s.close()


def step():
    d = 16 if g.position()[0] < 5 else 32
    before = g.position()
    for _ in range(3):
        g.press(d, 7, 36)
        if g.position() != before:
            break
    assert g.position() != before, g.position()


PRICES = {114: 200, 115: 350, 116: 450}
LENGTH = {114: 100, 115: 200, 116: 250}
YESNO = 0x0820CA29


def bag():
    return [s.quantity(n) for n in PRICES]


def badges():
    return sum(g.flag(bank + j) for bank in (0xB5D, 0x1AB0) for j in range(8))


def expire(item, short=False):
    # Na primeira aplicação percorrer a duração completa. Nos testes de
    # cancelamento, avançar o contador até o último passo antes de andar.
    if short:
        s.native(0x0811E534, 0x4021, 1)
    steps = g.var(0x4021)
    assert steps == (1 if short else LENGTH[item])
    for remaining in range(steps - 1, -1, -1):
        step()
        assert g.var(0x4021) == remaining, (item, remaining, g.var(0x4021))
    c.frames(100, 0)
    assert not g.unlocked()
    assert s.task(YESNO) == bool(s.quantity(item)), (item, bag(), g.var(0x40DF))
    return steps


def answer(item, how):
    before = bag()
    if how == "no":
        s.key(128)
    s.key(2 if how == "b" else 1)
    s.close()
    want = before.copy()
    if how == "yes":
        want[item - 114] -= 1
    assert bag() == want, (how, bag(), want)
    assert g.var(0x4021) == (LENGTH[item] if how == "yes" else 0)
    assert g.var(0x40DF) == (item if how == "yes" else 0)
    return [before, bag(), g.var(0x4021)]


def check():
    report = dict(rom=sha256(rom.read_bytes()).hexdigest(), insignias=badges(), lojas={}, itens={})
    assert badges() == 0 and bag() == [0, 0, 0]
    for room, x in [((39, 3), 4), ((2, 4), 3), ((40, 3), 4)]:
        stock = shop(room, x)
        assert all(stock.count(n) == 1 for n in PRICES) and not badges()
        rec = [s.purchase(stock, n, price, True) for n, price in PRICES.items()]
        report["lojas"]["%s.%s" % room] = dict(estoque=stock, compras=rec)
        s.close()
    assert bag() == [3, 3, 3] and s.balance() == 0
    for item in PRICES:
        assert s.native(0x0816869C, item, 2)
    g.warp((39, 3), 4, 6)
    c.frames(100, 0)
    for item in PRICES:
        row = report["itens"][item] = {}
        use(item)
        assert (g.var(0x40DF), g.var(0x4021), s.quantity(item)) == (item, LENGTH[item], 4)
        if item == 115:
            row["save"] = g.save_continue(folder / "super.sav")
            g.fast_text()
            assert (g.var(0x40DF), g.var(0x4021), s.quantity(item)) == (item, 200, 4)
        row["passos"] = expire(item)
        g.photo("renovar-" + str(item))
        row["yes"] = answer(item, "yes")
        expire(item, True)
        row["yes2"] = answer(item, "yes")
        expire(item, True)
        row["no"] = answer(item, "no")
        use(item)
        expire(item, True)
        row["b"] = answer(item, "b")
        use(item)
        assert not s.quantity(item)
        expire(item, True)
        row["empty"] = answer(item, "empty")
        print(ed, item, row, flush=True)
    assert not badges() and not any(bag())
    # Uma Isca usa o bit alto do contador e deve continuar no fluxo original.
    assert s.native(0x0816869C, 117, 2)
    use(117)
    assert g.var(0x4021) == 0x8000 + 100 and not g.var(0x40DF)
    s.native(0x0811E534, 0x4021, 0x8001)
    step()
    c.frames(100, 0)
    assert s.task(YESNO)
    s.key(2)
    s.close()
    assert s.quantity(117) == 1 and not g.var(0x40DF)
    report["isca"] = s.quantity(117)
    (folder / "resultado.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    g, s = boot()
    try:
        check()
    finally:
        c.stop()
