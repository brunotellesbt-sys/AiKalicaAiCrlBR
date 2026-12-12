"""Check AREA, Surf, island ferries and alternate legendary encounters in mGBA."""

import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [
    str(ROOT / p)
    for p in (
        "Aqui/provas-gen1-4/ia4/camaras",
        "mods/hoenn/gen1-4-dewford-ivs",
        "Aqui/provas-gen1-4/ia3/fechamento",
    )
]
from testar import ACTION, BAG, BAG_POCKET, BATTLE, FIELD, Run, fingerprint, place, stock_ball
from test_services import Services
from percursos import transfer
from preparar_save import prepare

SITES = {
    "Genesis-Mewtwo": ((97, 51), (5, 5), 1),
    "Cerulean": ((35, 74), (7, 13), 3),
    "Genesis-Mew": ((97, 52), (6, 5), 1),
    "Faraway": ((26, 57), (13, 15), 1),
    "Rusturf": ((98, 32), (4, 23), 1),
    "Birth": ((26, 58), (15, 13), 1),
}
PAIRS = {150: ("Genesis-Mewtwo", "Cerulean"), 151: ("Genesis-Mew", "Faraway"), 386: ("Rusturf", "Birth")}
DEX = 0x081BF850
DIRECTIONS = {"U": 64, "D": 128, "L": 32, "R": 16}
# End next to the moving rock, turn in place, then interact. The game checks the step budget.
TRIANGLE = [
    ("", "U"),
    ("LLLD", "L"),
    ("UUUUURRR", "U"),
    ("RRRRDDDD", "D"),
    ("UULLLLLL", "L"),
    ("RRRR", "R"),
    ("DDLL", "D"),
    ("DLLL", "L"),
    ("RRRRRR", "R"),
    ("LLL", "D"),
    ("UUU", "U"),
]


def visit(run, site):
    mid, point, actor = SITES[site]
    place(run, mid, point)
    assert run.location() == mid and run.position() == point
    return actor in run.visible()


def challenge(run, site, face=64):
    if site == "Birth":
        for i, (walk, face) in enumerate(TRIANGLE):
            for step in walk:
                previous = run.position()
                for _ in range(40):
                    run.c.frames(1, DIRECTIONS[step])
                    if run.position() != previous:
                        break
                else:
                    raise AssertionError(("Triângulo", i, previous))
                run.c.frames(17, 0)
            assert run.var(0x4035) == i and (i == 0 or run.var(0x4034) == len(walk))
            run.press(DIRECTIONS[face], 2, 20)
            run.press(1, wait=120)
        assert run.c.read16(0x02001506) == 2
    else:
        run.press(face, 2, 25)
        run.press(1, wait=110)


def battle(run, dex, site, face=64):
    challenge(run, site, face)
    for _ in range(110):
        if run.c.read32(0x030067D8) == BATTLE and fingerprint(run, (154, 126, 233, 151)) == ACTION:
            assert run.c.read16(0x02000460) == dex, (dex, run.c.read16(0x02000460))
            return
        run.press(1, wait=56)
    raise AssertionError(
        ("Sem batalha", dex, site, run.location(), run.position(), run.visible(), run.c.read16(0x02001506))
    )


def throw(run):
    run.press(16, wait=15)
    run.press(1, wait=200)
    assert run.c.read32(0x030067D8) == BAG
    for _ in range(8):
        if run.c.read8(BAG_POCKET) == 1:
            break
        run.press(16, wait=150)
    else:
        raise AssertionError("Bolso de bolas")
    for _ in range(3):
        run.press(64, wait=30)
    run.press(1, wait=110)
    run.press(1, wait=760)
    for _ in range(3):
        run.press(1, wait=210)
    for _ in range(12):
        if run.unlocked():
            break
        run.press(2, wait=160)
    assert run.unlocked() and run.c.read8(0x02000148) == 7


def in_order(core, rom, seed, folder, dex, first, second):
    run = Run(core, rom, seed, folder, field_callback=FIELD)
    svc = Services(run)
    try:
        assert not svc.native(DEX, dex, 1)
        assert visit(run, first), (first, run.visible())
        stock_ball(run)
        battle(run, dex, first)
        throw(run)
        assert svc.native(DEX, dex, 1)
        save = folder / f"{first}.sav"
        digest = svc.save_and_continue(save)
        assert svc.native(DEX, dex, 1)
        visible = visit(run, second)
        if visible:
            # Check the actual refusal message, since the triangle also returns code 2.
            raw = rom.read_bytes()
            address = 0x3E999D
            refusal = raw[address : raw.index(b"\xff", address)]
            challenge(run, second)
            for _ in range(150):
                assert core.read32(0x030067D8) != BATTLE, (first, second)
                if (
                    core.read16(0x02001506) == 2
                    and bytes(core.read8(0x0203AEC0 + i) for i in range(len(refusal))) == refusal
                ):
                    break
                run.press(1, wait=18)
            else:
                raise AssertionError(
                    ("Sem recusa", second, run.visible(), run.position(), core.read16(0x02001506))
                )
            result = "espécie já capturada"
        else:
            result = "ator ausente"
        return dict(
            dex=dex,
            primeiro=first,
            segundo=second,
            resultado_batalha=7,
            save_sha256=digest,
            segundo_apos_continue=result,
        )
    finally:
        core.stop()


def end_without_catching(run, escape):
    core = run.c
    # Adjust only the active party member's temporary battle stats.
    player = 0x020003D4
    core.write16(player + 6, 1200)
    if escape:
        run.press(128, wait=15)
        run.press(16, wait=15)
        assert core.read8(0x02000360) == 3
        run.press(1, wait=220)
    else:
        core.write16(player + 2, 1800)
        core.write16(player + 8, 1800)
        run.press(1, wait=25)
        run.press(1, wait=450)
    for _ in range(100):
        if run.unlocked():
            break
        run.press(1 if core.read32(0x030067D8) == BATTLE else 2, wait=80)
    outcome = core.read8(0x02000148)
    assert run.unlocked() and outcome == (4 if escape else 1), (run.location(), run.position(), outcome)
    return outcome


def hall_of_fame(run, site, dex):
    # Isolate the post-League script. This does not play the League or alter the capture flag.
    event, flag = {
        "Birth": (0x08389F63, 0x1AC),
        "Faraway": (0x08389F63, 0x1C7),
        "Cerulean": (0x08389FA7, 0x1A38),
    }[site]
    assert run.unlocked() and run.flag(flag)
    ctx = 0x030017D0
    data = b"\x04" + struct.pack("<I", event) + b"\x02"
    c = run.c
    c.write32(ctx, 0x100)
    for i, value in enumerate(data):
        c.write8(ctx + 16 + i, value)
    c.write32(ctx + 8, ctx + 16)
    c.write8(ctx - 4, 1)
    c.write8(ctx - 3, 0)
    c.frames(30, 0)
    assert run.unlocked()
    available = visit(run, site)
    assert available == (site != "Cerulean") and run.flag(flag) != available
    if available:
        battle(run, dex, site)
    return dict(script=hex(event), flag_derrota=hex(flag), reabriu=available)


def retry(core, rom, seed, folder, dex, site, chamber):
    run = Run(core, rom, seed, folder, field_callback=FIELD)
    svc = Services(run)
    try:
        assert not svc.native(DEX, dex, 1)
        svc.native(0x0820E47C)  # HealPlayerParty, including the first move's PP
        assert visit(run, site)
        battle(run, dex, site)
        escape = end_without_catching(run, True)
        assert not svc.native(DEX, dex, 1)
        assert visit(run, site)
        battle(run, dex, site)
        ko = end_without_catching(run, False)
        assert not svc.native(DEX, dex, 1)
        digest = svc.save_and_continue(folder / f"{site}-ko.sav")
        assert not svc.native(DEX, dex, 1)
        available = visit(run, site)
        assert available == (site == chamber), (site, available)
        if not available:
            assert visit(run, chamber)
        battle(run, dex, chamber)
        reset = None
        if site != chamber:
            # A second boot of the same post-KO battery keeps these checks independent.
            core.stop()
            run.boot(folder / f"{site}-ko.sav")
            reset = hall_of_fame(run, site, dex)
        return dict(
            rotina_pos_liga=reset,
            dex=dex,
            local=site,
            fuga=escape,
            reabriu_apos_fuga=True,
            nocaute=ko,
            capturado_apos_continue=False,
            save_apos_nocaute=digest,
            reapareceu_no_mesmo_local=available,
            nova_batalha=chamber,
        )
    finally:
        core.stop()


HARBOR = (13, 10)
SS_TICKET = 727
# Item, authorization flag, first presentation flag, state variable, landing map, landing position
TICKETS = {
    "Birth": (730, 0xBCB, 0x1AF, 0x400D, (26, 59), (8, 4)),
    "Faraway": (731, 0xBCC, 0x1B0, 0x400C, (26, 56), (13, 38)),
}
PIER = {
    "Birth": "UU",
    "Faraway": "URRUUUUUUUURUUURUUUUUULLDDDLDDDLDDDLLUUUULUUUUUUULUUURRRRRURUUULLLLLLUUUURRRRRRDRDRRRRRRUU",
}
INTERIOR = {"Birth": "U" * 11, "Faraway": "UUUUUUURRRRRRLLDRLL"}
KEYS = {"U": "up", "L": "left", "R": "right", "D": "down"}


def walk(run, keys):
    for key in keys:
        run.walk(KEYS[key], 1)


def reverse(keys):
    return keys[::-1].translate(str.maketrans("UDLR", "DURL"))


def board(run, site, missing):
    item, flag, shown, status, port, point = TICKETS[site]
    svc = Services(run)
    place(run, HARBOR, (8, 11))
    assert run.flag(0xB5A) and not run.flag(flag) and not run.flag(shown)
    for key, skip in [(SS_TICKET, "ss"), (item, "item")]:
        assert not svc.native(0x08167CA4, key, 1)
        if missing != skip:
            assert svc.native(0x0816869C, key, 1)
            assert svc.native(0x08167CA4, key, 1)
    if missing != "flag":
        svc.native(0x0811E630, flag)
        assert run.flag(flag)
    run.press(64, 2, 22)
    run.press(1, wait=150)
    assert not run.unlocked()
    for _ in range(70):
        if run.unlocked() or run.location() != HARBOR:
            break
        run.press(2 if missing else 1, wait=70)
    run.c.frames(180, 0)
    assert run.unlocked()
    if missing:
        assert run.location() == HARBOR and run.position() == (8, 11)
        assert not run.flag(shown) and run.var(status) == 0
        return dict(falta=missing, estado=run.var(status), apresentado=run.flag(shown))
    assert run.location() == port and run.position() == point and run.flag(shown)
    return dict(mapa=port, desembarque=point, apresentado=run.flag(shown))


def route(run, site, save):
    item, flag, shown, _, port, point = TICKETS[site]
    svc = Services(run)
    dex, room, face = (386, (26, 58), 64) if site == "Birth" else (151, (26, 57), 128)
    assert not svc.native(DEX, dex, 1)
    stock_ball(run)
    walk(run, PIER[site][:-1])
    transfer(run, 64, room)
    walk(run, INTERIOR[site])
    assert 1 in run.visible()
    battle(run, dex, site, face)
    pos = run.position()
    throw(run)
    digest = svc.save_and_continue(save)
    assert svc.native(DEX, dex, 1) and run.flag(flag) and run.flag(shown)
    assert svc.native(0x08167CA4, item, 1)
    walk(run, "D" * 12 if site == "Birth" else reverse(INTERIOR[site])[:-1])
    # Both exits are arrows. Step onto the tile, then press Down once more.
    run.walk("down", 1)
    transfer(run, 128, port)
    walk(run, reverse(PIER[site])[1:])
    assert run.position() == point
    run.press(128, 2, 22)
    run.press(1, wait=140)
    for _ in range(40):
        if run.location() == HARBOR or run.unlocked():
            break
        run.press(1, wait=75)
    run.c.frames(180, 0)
    assert run.location() == HARBOR and run.unlocked()
    assert svc.native(DEX, dex, 1)
    return dict(
        dex=dex,
        posicao_batalha=pos,
        save_sha256=digest,
        retorno=run.location(),
        posicao_final=run.position(),
    )


def voyage(core, rom, seed, folder, site):
    controls = []
    for missing in ["ss", "item", "flag", None]:
        run = Run(core, rom, seed, folder, field_callback=FIELD)
        try:
            result = board(run, site, missing)
            if missing:
                controls.append(result)
            else:
                result["controles"] = controls
                result["viagem"] = route(run, site, folder / (site + "-ilha.sav"))
                return result
        finally:
            core.stop()


def area(core, rom, seed, folder, dex):
    run = Run(core, rom, seed, folder, field_callback=FIELD)
    svc = Services(run)
    try:
        svc.native(DEX, dex, 2)  # Register seen solely to open its entry, never the captured bit.
        run.press(8, wait=100)
        items = [core.read8(0x0203AEA0 + i) for i in range(core.read8(0x0203AEAE))]
        target = next(
            i for i, k in enumerate(items) if core.read32(0x09091950 + 8 * k + 4) & ~1 == 0x0821E270
        )
        for _ in items:
            if core.read8(0x0203AE9C) == target:
                break
            run.press(128)
        run.press(1, wait=400)
        view = core.read32(0x02036580)
        assert view
        for _ in range(15000):
            species = core.read16(view + 4 * core.read16(view + 0x100A))
            if species == dex:
                break
            core.frames(1, 128 if species < dex else 64)
        else:
            raise AssertionError(("Lista", dex, species))
        core.frames(70, 0)
        for _ in range(16):
            run.press(1, wait=50)
            state = core.read32(0x02009A74)
            if state:
                break
        core.frames(100, 0)
        assert state and core.read16(state + 4) == dex
        markers = []
        for i in range(core.read8(state + 38)):
            sprite = 0x02039D50 + 68 * core.read8(state + 6 + i)
            markers.append((core.read16(sprite + 32) - 8, core.read16(sprite + 34) - 24))
        return markers
    finally:
        core.stop()


def surf(core, rom, ed, folder, badges):
    seed = folder / "surf.sav"
    seed.write_bytes(prepare(ed, "surf", "JourneyAtlasScene021", 2, 5))
    run = Run(core, rom, seed, folder, field_callback=FIELD)
    try:
        assert run.location() == (91, 32) and run.position() == (2, 5) and core.read8(0x02001560) & 8
        service = Services(run)
        flags = [start + i for start in (0xB5D, 0x1AB0) for i in range(8)]
        for index, flag in enumerate(flags):
            addr = core.read32(0x030052CC) + 0x1E30 + flag // 8
            bit = 1 << (flag % 8)
            core.write8(addr, (core.read8(addr) & ~bit) | (bit if index < badges else 0))
        assert sum(run.flag(f) for f in flags) == badges
        phase = service.native(0x081799CC)
        assert phase == badges // 6, (phase, badges)
        direction = 16
        steps = 0
        for _ in range(1200):
            if core.read32(0x030067D8) == BATTLE:
                break
            if not run.unlocked():
                # The original Surf battery starts with a Repel. Decline to renew it.
                run.press(2, wait=30)
                continue
            x, y = run.position()
            assert 1 <= x <= 4 and y == 5
            if x == 1:
                direction = 16
            if x == 4:
                direction = 32
            for _ in range(40):
                core.frames(1, direction)
                if run.position() != (x, y):
                    steps += 1
                    break
            core.frames(10, 0)
        else:
            raise AssertionError("Encontro de Surf")
        core.frames(500, 0)
        species = core.read16(0x02000460)
        assert species in ((320,), (320, 321), (321,))[phase], (badges, phase, species)
        x, y = run.position()
        assert (603 + x) // 8 == 75 and (478 + y) // 8 == 60
        return dict(
            mapa="JourneyAtlasScene021",
            insignias_regionais=badges,
            fase=phase,
            inicio=[2, 5],
            passos=steps,
            posicao_batalha=list(run.position()),
            especie=species,
        )
    finally:
        core.stop()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=["Normal", "Hard"])
    for n in ("parent", "candidate", "bridge", "output"):
        p.add_argument(n, type=Path)
    p.add_argument(
        "--case", choices=["area", "surf", "retry", "captures", "ferry", *SITES, "all"], default="all"
    )
    p.add_argument("--profile", choices=["183-campanha", "184-interiores", "v11"], default="183-campanha")
    a = p.parse_args()
    base = a.parent.resolve()
    rom = a.candidate.resolve()
    profile = json.loads((ROOT / "mods/hoenn/gen1-4-lavender-habitats/validation.json").read_bytes())[
        a.edition
    ]
    if a.profile == "v11":
        manifest = ROOT / "mods/hoenn/gen1-4-campaign-v11/validation.json"
        version = json.loads(manifest.read_bytes())[a.edition]
        profile = dict(entrada=version["campaign_183_sha256"], saida=version["rom_sha256"])
    else:
        profile = profile[a.profile]
    assert (
        sha256(base.read_bytes()).hexdigest() == profile["entrada"]
        and sha256(rom.read_bytes()).hexdigest() == profile["saida"]
    )
    core = ctypes.CDLL(str(a.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{a.edition.lower()}-24-insignias.sav"
    result = dict(
        rom=profile["saida"], base=profile["entrada"], save_origem=sha256(seed.read_bytes()).hexdigest()
    )
    if a.profile == "v11":
        result["rom_sha256"] = profile["saida"]
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        if a.case in ("all", "area"):
            sys.path.insert(0, str(ROOT / "tools/hoenn"))
            from prepare_lavender_coast_cut import CUT

            result["area"] = {}
            for dex in (320, 321):
                before = area(core, base, seed, folder, dex)
                after = area(core, rom, seed, folder, dex)
                assert len(before) == 32 and len(after) == 29 and (75, 60) in after
                assert (
                    set(before) - set(after) == {(81, 56), (88, 54), (74, 58), (75, 59)}
                    and not set(after) & CUT
                )
                result["area"][dex] = dict(antes=before, depois=after)
            fixed = {385: (138, 94), 485: (48, 75), 488: (182, 72), 491: (182, 72), 492: (68, 14)}
            result["camaras"] = {}
            for dex, expected in fixed.items():
                markers = area(core, rom, seed, folder, dex)
                assert markers == [expected], (dex, markers)
                result["camaras"][dex] = markers
        if a.case in ("all", "surf"):
            result["surf"] = [surf(core, rom, a.edition, folder, badges) for badges in (0, 6, 12)]
        if a.case in ("ferry", "all"):
            result["ilhas"] = {site: voyage(core, rom, seed, folder, site) for site in TICKETS}
        if a.case in SITES or a.case in ("captures", "all"):
            result["capturas"] = []
            for dex, pair in PAIRS.items():
                for first, second in (pair, pair[::-1]):
                    if a.case in ("all", "captures", first):
                        result["capturas"].append(in_order(core, rom, seed, folder, dex, first, second))
        if a.case in ("retry", "all"):
            result["retomadas"] = [
                retry(core, rom, seed, folder, dex, site, pair[0])
                for dex, pair in PAIRS.items()
                for site in pair
            ]
    a.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
