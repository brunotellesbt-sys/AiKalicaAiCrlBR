"""Travel with the restored Eon Ticket and the AuroraTicket from #190 in mGBA."""

import argparse
import ctypes
import json
from pathlib import Path
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

from bilhetes import (
    FIELD,
    HERE,
    MOSSDEEP,
    PACK,
    PERMIT,
    SHOWN,
    Run,
    Services,
    apply,
    bag,
    digest,
    face,
    finish,
    place,
    transfer,
    walk,
)

AURORA, PRESENTED = 0xBCB, 0x1AF
LILYCOVE, VERMILION = (13, 10), (37, 5)
HOENN = {2: ((26, 9), (13, 22)), 4: ((26, 59), (8, 4))}
KANTO = (36, 58)
TRI_PASS, RAINBOW_PASS, RUBY = 753, 754, 756
SHIP, CELIO = 0x417E, 0x4176
MENU, CURSOR = 0x0820CBA1, 0x02035B26
TICKETS = dict(SS=1, Eon=1, Aurora=1, OldSeaMap=0)


def stock(run):
    assert run.flag(PERMIT) and run.flag(AURORA) and bag(run) == TICKETS


def scientist(run):
    assert run.var(0x40FE) == 7 and run.flag(PERMIT) and not run.flag(AURORA)
    assert bag(run) == dict(TICKETS, Aurora=0)
    place(run, (0, 6), (38, 10))
    walk(run, MOSSDEEP)
    transfer(run, 64, (14, 9))
    walk(run, "UUUUUULLLLL")
    assert run.position() == (2, 3)
    face(run, 64)
    assert run.c.read16(0x02001504) == 2
    finish(run)
    stock(run)
    saved = Services(run).save_and_continue(run.folder / "ambos.sav")
    stock(run)
    assert not run.flag(SHOWN) and not run.flag(PRESENTED)
    return saved


def sail_back(run, city):
    face(run, 128)
    for _ in range(75):
        if run.location() == city or run.unlocked():
            break
        run.press(1, wait=70)
    run.c.frames(330, 0)
    expected = (8, 11) if city == LILYCOVE else (23, 32)
    assert run.location() == city and run.position() == expected and run.unlocked()
    stock(run)


def select(run, target):
    svc = Services(run)
    face(run, 64)
    for _ in range(50):
        if svc.task(MENU):
            break
        run.press(1, wait=70)
    else:
        raise AssertionError("Lista de destinos de Lilycove")
    run.c.frames(40, 0)
    choices = [run.c.read8(0x030018B8 + i) for i in range(7)]
    choices = choices[: choices.index(255)]
    assert choices in ([2, 4, 6], [0, 2, 4, 6])
    # The cursor starts on Exit. Select by destination ID, not an assumed row.
    assert run.c.read8(CURSOR) == len(choices) - 1
    for _ in range(len(choices) - 1 - choices.index(target)):
        run.press(64, wait=22)
    assert choices[run.c.read8(CURSOR)] == target
    run.press(2 if target == 6 else 1, wait=90)
    for _ in range(50):
        if run.unlocked() or run.location() != LILYCOVE:
            break
        run.press(1, wait=80)
    run.c.frames(200, 0)
    assert run.unlocked() and run.flag(SHOWN) and run.flag(PRESENTED)
    stock(run)
    assert (run.location(), run.position()) == HOENN.get(target, (LILYCOVE, (8, 11)))
    receipt = dict(menu=choices, opcao=target, mapa=run.location(), posicao=run.position())
    if target != 6:
        sail_back(run, LILYCOVE)
        receipt["retorno"] = run.position()
    return receipt


def lilycove(run, order):
    place(run, (0, 5), (12, 33))
    transfer(run, 64, LILYCOVE)
    walk(run, "UUULLL")
    assert run.position() == (8, 11)
    legs = []
    for index, choice in enumerate(order):
        trip = select(run, choice)
        assert trip["menu"] == ([2, 4, 6] if index == 0 else [0, 2, 4, 6])
        if index == 0:
            trip["save"] = Services(run).save_and_continue(run.folder / f"porto-{choice}.sav")
            stock(run)
            assert run.flag(SHOWN) and run.flag(PRESENTED)
        legs.append(trip)
    return legs


def passes(run, svc):
    def inventory():
        return [svc.native(0x08168450, item) for item in (TRI_PASS, RAINBOW_PASS, RUBY)]

    assert run.var(CELIO) == 0 and inventory() == [0, 0, 0]
    place(run, (37, 12), (14, 6))
    transfer(run, 64, (64, 0))
    for _ in range(140):
        if run.unlocked():
            break
        run.press(1, wait=75)
    first = inventory()
    assert run.var(CELIO) == 1 and first == [1, 0, 0]
    # Position at the last room of Mt. Ember. The Ruby is picked up via interaction.
    place(run, (35, 102), (7, 8))
    assert not run.flag(0x119A) and 1 in run.visible()
    face(run, 64)
    finish(run)
    ruby = inventory()
    assert run.flag(0x119A) and ruby == [1, 0, 1]
    place(run, (64, 0), (15, 7))
    face(run, 64)
    finish(run)
    final = inventory()
    assert run.var(CELIO) == 5 and final == [0, 1, 0]
    return dict(tri_pass_rainbow_pass_ruby=[first, ruby, final], celio=run.var(CELIO))


def captain(run):
    assert run.var(SHIP) == 0 and not run.flag(0x1169)
    place(run, (35, 11), (5, 5))
    face(run, 64)
    finish(run)
    assert run.var(SHIP) == 1 and run.flag(0x1169)
    place(run, (35, 5), (19, 2))
    transfer(run, 64, (35, 4))
    for _ in range(80):
        if run.unlocked() and run.location() == VERMILION:
            break
        run.c.frames(80, 0)
    assert run.unlocked() and run.location() == VERMILION and run.position() == (23, 32)
    assert run.var(SHIP) == 3


def vermilion(run):
    svc = Services(run)
    report = passes(run, svc)
    captain(run)
    report["saida_ss_anne"] = run.var(SHIP)
    report["save_porto"] = svc.save_and_continue(run.folder / "vermilion.sav")
    stock(run)
    assert not run.flag(PRESENTED) and not run.flag(SHOWN)
    walk(run, "R")
    assert run.position() == (24, 32)
    face(run, 128)
    menus = []
    for _ in range(100):
        if run.unlocked() or run.location() != VERMILION:
            break
        if svc.task(MENU):
            run.c.frames(25, 0)
            menus.append(hex(run.c.read32(0x030017D8)))
            assert run.c.read8(CURSOR) == 0
            run.press(128, wait=28)
            assert run.c.read8(CURSOR) == 1
        run.press(1, wait=80)
    run.c.frames(340, 0)
    assert menus == ["0x83e4f05", "0x8340abf"]
    assert run.location() == KANTO and run.position() == (8, 5)
    assert run.flag(PRESENTED) and not run.flag(SHOWN)
    report.update(menus=menus, desembarque=run.location(), posicao=run.position())
    walk(run, "UU")
    transfer(run, 64, (36, 56))
    walk(run, "U" * 11)
    assert run.position() == (15, 13) and 1 in run.visible()
    report["save_triangulo"] = svc.save_and_continue(run.folder / "triangulo.sav")
    assert 1 in run.visible() and run.var(0x4035) == 0
    walk(run, "D" * 11)
    transfer(run, 128, KANTO)
    walk(run, "DD")
    assert run.position() == (8, 5)
    sail_back(run, VERMILION)
    report["save_retorno"] = svc.save_and_continue(run.folder / "retorno.sav")
    stock(run)
    assert run.flag(PRESENTED) and not run.flag(SHOWN) and svc.native(0x08168450, RAINBOW_PASS) == 1
    report.update(retorno=run.location(), posicao_final=run.position(), bolsa=bag(run))
    return report


def validate(c, ed, rom, source, folder):
    record = json.loads((HERE / f"recuperacao-{ed}.json").read_bytes())
    assert digest(rom) == record["candidata"]
    seed = folder / "recuperado.sav"
    with ZipFile(source) as z:
        seed.write_bytes(z.read(f"{ed}/recuperado.sav"))
    assert digest(seed) == record["recuperacao"]["save_recuperado"]
    result = dict(candidata=digest(rom), recuperado=digest(seed), lilycove=[])
    try:
        run = Run(c, rom, seed, folder, FIELD)
        result["ambos"] = scientist(run)
    finally:
        c.stop()
    for order in ((2, 4), (4, 2), (6, 2, 4), None):
        try:
            run = Run(c, rom, folder / "ambos.sav", folder, FIELD)
            stock(run)
            if order:
                result["lilycove"].append(lilycove(run, order))
            else:
                result["vermilion"] = vermilion(run)
        finally:
            c.stop()
    return result


def main():
    if not __debug__:
        raise RuntimeError("Execute sem -O para manter os testes ativos")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=["Normal", "Hard"])
    for key in ("v11", "bridge", "output"):
        p.add_argument(key, type=Path)
    a = p.parse_args()
    meta = json.loads((PACK / "recuperacao.json").read_bytes())[a.edition]
    patch = PACK / f"{a.edition}-recuperacao.bps"
    assert digest(a.v11) == meta["parent_sha256"] and digest(patch) == meta["patch_sha256"]
    c = ctypes.CDLL(str(a.bridge.resolve()))
    c.image.restype = ctypes.c_void_p
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        rom = folder / "candidata.gba"
        rom.write_bytes(apply(patch.read_bytes(), a.v11.read_bytes()))
        assert digest(rom) == meta["rom_sha256"]
        report = validate(c, a.edition, rom, HERE / f"recuperacao-{a.edition}.zip", folder)
        with ZipFile(a.output.with_suffix(".zip"), "w", compression=ZIP_DEFLATED) as z:
            for name in ("ambos", "porto-2", "porto-4", "porto-6", "vermilion", "triangulo", "retorno"):
                z.write(folder / f"{name}.sav", f"{a.edition}/{name}.sav")
        a.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
