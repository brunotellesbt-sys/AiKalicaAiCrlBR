"""Exercise the existing family and Eon Ticket scripts, the island and legacy chamber saves."""

import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
PACK = ROOT / "mods/hoenn/gen1-4-eon-ticket"
V11 = ROOT / "mods/hoenn/gen1-4-campaign-v11"
sys.path[:0] = [str(HERE.parent / "lavender"), str(ROOT / "tools/unova")]
from bps import apply
from provas import (
    ACTION,
    BATTLE,
    DEX,
    FIELD,
    Run,
    Services,
    battle,
    fingerprint,
    place,
    reverse,
    stock_ball,
    throw,
    transfer,
    walk,
)

SS, EON, AURORA, OLD_MAP = 727, 728, 730, 731
PENDING, PERMIT, SHOWN = 0x403F, 0xBA9, 0x1AE
NAMES = {SS: "SS", EON: "Eon", AURORA: "Aurora", OLD_MAP: "OldSeaMap"}
CHAMBERS = {380: ((97, 20), (12, 27)), 381: ((97, 21), (5, 6))}
CROSSING = "URRUUUUURRRRURRRRRUUUUUUULLLLLDLLLULUU"
MOSSDEEP = "LLLDDDDDDDDDRRRRRRDDRDRDRRDRRRDRDDRRRDRDRRRRUUUUUURRRRRRUUUUUUUR"
RUSTURF = "LL" + "D" * 17 + "L" * 9 + "DDDL"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def bag(run):
    svc = Services(run)
    return {name: svc.native(0x08168450, item) for item, name in NAMES.items()}


def fill(run, item):
    # The test copy uses 96 Mach Bikes solely to exercise the native rejection path.
    c = run.c
    pocket = 0x02006B74 + 4 * 8
    addr = c.read32(pocket)
    capacity = c.read16(pocket + 4) & 1023
    assert capacity == 96
    original = bytes(c.read8(addr + i) for i in range(capacity * 4))
    svc = Services(run)
    for i in range(capacity):
        svc.native(0x08167760, pocket, i, 0x102C3)
    assert not svc.native(0x08167F60, item, 1)
    return original


def restore(run, original):
    addr = run.c.read32(0x02006B74 + 4 * 8)
    for i, value in enumerate(original):
        run.c.write8(addr + i, value)


def face(run, direction):
    run.press(direction, 2, 22)
    run.press(1, wait=80)
    assert not run.unlocked(), (run.location(), run.position())


def message(run, offset):
    text = 0x0203AEC0
    for i in range(510):
        b = run.c.read8(0x08000000 + offset + i)
        if run.c.read8(text + i) != b:
            return False
        if b == 255:
            return True
    raise AssertionError("Mensagem sem fim")


def finish(run, button=1):
    for _ in range(80):
        if run.unlocked():
            return
        run.press(button, wait=50)
    raise AssertionError(("Diálogo", run.location(), run.position()))


def family(run, color, full):
    svc = Services(run)
    assert run.flag(0xB5A) and run.var(0x40F7) == 17 and not run.flag(0x123) and not run.flag(0xFF)
    assert not any(bag(run).values())
    if run.location() != (1, 1):
        place(run, (1, 1), (6, 6))
    assert run.position() == (6, 6)
    walk(run, "RUUUU")
    transfer(run, 64, (1, 0))
    walk(run, "LLDDLLLL")
    assert run.position() == (2, 5)
    if full:
        original = fill(run, SS)
        face(run, 128)
        finish(run)
        assert not run.flag(0x123) and not run.flag(0xFF) and not bag(run)["SS"]
        restore(run, original)
    face(run, 128)
    for _ in range(70):
        if svc.task(0x0820CBA1) or svc.task(0x0820CBA0):
            break
        run.press(1, wait=50)
    else:
        raise AssertionError("Escolha da notícia")
    if color:
        run.press(128, wait=25)
    run.press(1, wait=70)
    finish(run)
    assert run.var(0x40D5) == color and run.flag(0x123) and run.flag(0xFF)
    receipt = bag(run)
    assert receipt == dict(SS=1, Eon=0, Aurora=0, OldSeaMap=0)
    save = svc.save_and_continue(run.folder / "mae.sav")
    face(run, 128)
    finish(run)
    assert bag(run) == receipt and run.var(0x40D5) == color
    assert not any(run.flag(f) for f in (PERMIT, 0xBCB, 0xBCC))
    return dict(cor=color, bolsa_cheia=full, apos_repetir=receipt, save=save)


def oldale(run):
    # The distribution itself is a fixture. No item, ship permit or receipt is injected.
    assert run.var(PENDING) == 0 and not run.flag(PERMIT)
    Services(run).native(0x0811E534, PENDING, 1)
    place(run, (2, 2), (2, 6))
    transfer(run, 32, (2, 3))
    run.c.frames(660, 0)
    finish(run)
    assert run.position() in ((2, 6), (2, 4))
    walk(run, "UUL" if run.position() == (2, 6) else "L")
    assert 4 in run.visible() and run.position() == (1, 4)


def gift_state(run):
    return dict(pendente=run.var(PENDING), autorizado=run.flag(PERMIT), quantidade=bag(run)["Eon"])


def collect(run):
    face(run, 64)
    assert run.c.read16(0x02001504) == 4
    warning = False
    for _ in range(55):
        if run.unlocked():
            return warning
        warning |= message(run, 0x38CFDF)
        run.press(1, wait=36)
    raise AssertionError("Atendente de Oldale")


def distribution(run, patched, full):
    oldale(run)
    pending = dict(pendente=1, autorizado=False, quantidade=0)
    lost = dict(pendente=0, autorizado=True, quantidade=0)
    received = dict(pendente=0, autorizado=True, quantidade=1)
    assert gift_state(run) == pending
    report = dict(bolsa_cheia=full)
    if full:
        original = fill(run, EON)
        report["aviso"] = collect(run)
        assert report["aviso"] == patched
        assert gift_state(run) == (pending if patched else lost)
        restore(run, original)
        report["save_apos_falha"] = Services(run).save_and_continue(run.folder / "pendente.sav")
        report["apos_continue"] = gift_state(run)
        assert report["apos_continue"] == (pending if patched else lost)
        if not patched:
            if 4 in run.visible():
                collect(run)
            assert gift_state(run) == lost
            report["nova_tentativa"] = gift_state(run)
            return report
    assert 4 in run.visible() and not collect(run)
    assert gift_state(run) == received
    report["apos_entrega"] = gift_state(run)
    collect(run)  # The same attendant is still on screen. Exercise the Wonder Card fallback.
    assert gift_state(run) == received
    report["save_apos_entrega"] = Services(run).save_and_continue(run.folder / "bilhete.sav")
    assert gift_state(run) == received
    report["apos_repetir"] = gift_state(run)
    return report


def sail(run):
    place(run, (13, 10), (8, 11))
    assert not run.flag(SHOWN)
    face(run, 64)
    for _ in range(70):
        if run.location() != (13, 10):
            break
        run.press(1, wait=70)
    run.c.frames(180, 0)
    assert run.flag(SHOWN) and run.location() == (26, 9) and run.position() == (13, 22)
    walk(run, CROSSING)
    assert run.position() == (15, 6)
    transfer(run, 64, (26, 10))
    walk(run, "UUUUULU")
    assert run.position() == (13, 12)


def island(run, dex, refusal=None):
    face(run, 64)
    found = False
    for _ in range(110):
        if run.c.read32(0x030067D8) == BATTLE:
            assert refusal is None
            if fingerprint(run, (154, 126, 233, 151)) == ACTION:
                assert run.c.read16(0x02000460) == dex
                return
        elif run.unlocked():
            assert refusal and found
            return
        elif refusal:
            found |= message(run, refusal)
        run.press(1, wait=42)
    raise AssertionError(("Southern Island", dex, refusal))


def capture(run, dex):
    throw(run)
    svc = Services(run)
    assert svc.native(DEX, dex, 1)
    save = svc.save_and_continue(run.folder / f"{dex}.sav")
    assert svc.native(DEX, dex, 1)
    return save


def eon(run, color, early):
    svc = Services(run)
    dex = 380 if color else 381
    other = 761 - dex
    assert run.var(0x40D5) == color and not any(svc.native(DEX, d, 1) for d in CHAMBERS)
    stock_ball(run)
    if early:
        sail(run)
        assert sum(run.flag(0xB5D + i) for i in range(8)) == 6
        island(run, dex, 0x3E995F)
        assert not svc.native(DEX, dex, 1) and not run.flag(0x1C9)
        before = svc.save_and_continue(run.folder / "cedo.sav")
        # Only the two missing Hoenn badges are supplied after the early visit.
        for i in (4, 6):
            svc.native(0x0811E630, 0xB5D + i)
        assert all(run.flag(base + i) for base in (0xB5D, 0x1AB0) for i in range(8))
        place(run, (26, 9), (15, 6))
        transfer(run, 64, (26, 10))
        walk(run, "UUUUULU")
        island(run, dex)
        saved = capture(run, dex)
        place(run, *CHAMBERS[dex])
        assert 1 not in run.visible()
        report = dict(primeiro="ilha", save_bloqueio=before, segundo="câmara vazia")
    else:
        place(run, *CHAMBERS[dex])
        battle(run, dex, "Estrelas")
        saved = capture(run, dex)
        sail(run)
        island(run, dex, 0x3E999D)
        report = dict(primeiro="câmara", segundo="recusa na ilha")
    assert run.var(0x40D5) == color and not svc.native(DEX, other, 1)
    place(run, *CHAMBERS[other])
    battle(run, other, "Estrelas")
    return dict(**report, dex=dex, save_captura=saved, outra_batalha=other)


def mossdeep(run):
    # The 24-badge save is already in Mossdeep after the Galactic ship. Start outside the gym.
    assert run.var(0x40FE) == 7 and run.location() == (14, 0)
    place(run, (0, 6), (38, 10))
    walk(run, MOSSDEEP)
    transfer(run, 64, (14, 9))
    walk(run, "UUUUUULLLLL")
    face(run, 64)
    assert run.c.read16(0x02001504) == 2 and message(run, 0x2DD3C2)
    finish(run, 2)
    walk(run, "R" * 11 + "U")
    transfer(run, 64, (14, 10))
    walk(run, "D" + "L" * 7)
    face(run, 64)
    assert run.c.read16(0x02001504) == 1 and message(run, 0x2DE3AC)
    finish(run, 2)
    walk(run, "R" * 7 + "DD" + "L" * 8)
    # Wait for the scientist's normal walk cycle to bring them alongside the player.
    c = run.c
    for _ in range(1400):
        if any(
            c.read8(a) & 1 and c.read8(a + 8) == 3 and (c.read16(a + 16), c.read16(a + 18)) == (12, 13)
            for a in range(0x02001590, 0x02001590 + 16 * 36, 36)
        ):
            run.press(128, 2, 8)
            run.press(1, wait=70)
            if not run.unlocked():
                break
        c.frames(4, 0)
    else:
        raise AssertionError("Cientista móvel")
    assert c.read16(0x02001504) == 3 and message(run, 0x2DE20B)
    finish(run, 2)
    walk(run, "R" * 8 + "UUU")
    transfer(run, 64, (14, 9))
    walk(run, "D" + "L" * 6 + "D" * 6)
    transfer(run, 128, (0, 6))
    assert run.position() == (64, 16)
    save = Services(run).save_and_continue(run.folder / "mossdeep.sav")
    assert run.var(0x40FE) == 7 and not run.flag(0xBCB) and not bag(run)["Aurora"]
    return dict(
        galactic=7,
        dialogos=["1F/2", "2F/1", "2F/3"],
        saida=run.position(),
        aurora=bag(run)["Aurora"],
        autorizado=run.flag(0xBCB),
        save=save,
    )


def rusturf(c, old, new, seed, folder, caught):
    run = Run(c, old, seed, folder, field_callback=FIELD)
    path = folder / f"rusturf-{caught}.sav"
    svc = Services(run)
    try:
        place(run, (24, 4), (31, 14))
        transfer(run, 128, (98, 32))
        walk(run, RUSTURF)
        assert run.position() == (4, 23) and run.var(0x40DC) == 10 and not svc.native(DEX, 386, 1)
        if caught:
            stock_ball(run)
            battle(run, 386, "Rusturf")
            throw(run)
        original = svc.save_and_continue(path)
    finally:
        c.stop()
    run = Run(c, new, path, folder, field_callback=FIELD)
    svc = Services(run)
    try:
        assert run.location() == (98, 32) and run.position() == (4, 23) and run.var(0x40DC) == 11
        assert bool(svc.native(DEX, 386, 1)) == caught == run.flag(0x1AD9)
        assert (1 in run.visible()) != caught
        walk(run, reverse(RUSTURF))
        transfer(run, 64, (24, 4))
        assert run.position() == (31, 15)
        walk(run, "LL")
        transfer(run, 128, (0, 14))
        assert run.position() == (8, 2)
        after = svc.save_and_continue(folder / "verdanturf.sav")
        assert run.var(0x40DC) == 11 and bool(svc.native(DEX, 386, 1)) == caught == run.flag(0x1AD9)
        return dict(
            capturado=caught,
            save_v10=original,
            save_v11=after,
            retorno=run.location(),
            posicao=run.position(),
        )
    finally:
        c.stop()


def audit(data):
    # Fixed script span between gStdScripts and gFieldEffectScriptPointers in these builds.
    start, end = 0x293408, 0x3F66A0

    def find(pattern):
        i = start
        matches = []
        while (i := data.find(pattern, i, end)) != -1:
            matches.append(hex(i))
            i += 1
        return matches

    result = {}
    for item, flag in ((EON, PERMIT), (AURORA, 0xBCB), (OLD_MAP, 0xBCC)):
        n = struct.pack("<H", item)
        f = struct.pack("<H", flag)
        marks = dict(
            additem=find(b"\x44" + n),
            giveitem=find(b"\x1a\x00\x80" + n),
            setvar=find(b"\x16\x00\x80" + n),
            checkitem=find(b"\x47" + n),
            setflag=find(b"\x29" + f),
            checkflag=find(b"\x2b" + f),
        )
        assert marks["checkitem"] and marks["checkflag"]
        if item == EON:
            assert marks["giveitem"] and marks["setflag"]
        else:
            assert not any(marks[k] for k in ("additem", "giveitem", "setvar", "setflag"))
        result[NAMES[item]] = marks
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=["Normal", "Hard"])
    for key in ("parent161", "bridge", "output"):
        p.add_argument(key, type=Path)
    p.add_argument("--case", choices=["all", "rusturf", "mossdeep", "eon"], default="all")
    a = p.parse_args()
    ed = a.edition
    metadata = json.loads((V11 / "validation.json").read_text())[ed]
    patch = json.loads((PACK / "validation.json").read_text())[ed]
    assert digest(a.parent161) == metadata["parent_sha256"]
    c = ctypes.CDLL(str(a.bridge.resolve()))
    c.image.restype = ctypes.c_void_p
    fixtures = ROOT / "Aqui/provas-ia2-gen1-4"
    campaign = fixtures / f"24-insignias/{ed.lower()}-24-insignias.sav"
    champion = fixtures / f"ligas-gen1-4/{ed.lower()}-hoenn-campeao.sav"
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        v11 = folder / "campanha.gba"
        candidate = folder / "ajuste.gba"
        for src, package, meta, target in (
            (a.parent161, V11, metadata, v11),
            (v11, PACK, patch, candidate),
        ):
            bps = package / f"{ed}.bps"
            assert digest(bps) == meta["patch_sha256"] and digest(src) == meta["parent_sha256"]
            target.write_bytes(apply(bps.read_bytes(), src.read_bytes()))
            assert digest(target) == meta["rom_sha256"]
        before, after = v11.read_bytes(), candidate.read_bytes()
        assert before[:0x39186D] == after[:0x39186D] and before[0x3918CC:] == after[0x3918CC:]
        report = dict(
            rom161=digest(a.parent161),
            v11=digest(v11),
            candidata=digest(candidate),
            campanha=digest(campaign),
            campeao=digest(champion),
            diretos_v11=audit(before),
        )
        if a.case in ("all", "rusturf"):
            report["rusturf"] = [
                rusturf(c, a.parent161, candidate, campaign, folder, caught) for caught in (False, True)
            ]
        if a.case in ("all", "mossdeep"):
            run = Run(c, v11, campaign, folder, field_callback=FIELD)
            try:
                report["mossdeep"] = mossdeep(run)
            finally:
                c.stop()
        if a.case in ("all", "eon"):
            report["v11_controles"] = []
            for full in (True, False):
                run = Run(c, v11, campaign, folder, field_callback=FIELD)
                try:
                    report["v11_controles"].append(distribution(run, False, full))
                finally:
                    c.stop()
            report["eon"] = []
            for early, seed in ((True, champion), (False, campaign)):
                for color in (0, 1):
                    run = Run(c, candidate, seed, folder, field_callback=FIELD)
                    try:
                        home = family(run, color, early and color == 1)
                        gift = distribution(run, True, early)
                        encounters = eon(run, color, early)
                        report["eon"].append(dict(mae=home, entrega=gift, encontros=encounters))
                    finally:
                        c.stop()
        a.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
