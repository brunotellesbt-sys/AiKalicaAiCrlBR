"""Run the private #200 + #202 cave and landing exercise in headless mGBA."""

import argparse
import ctypes
import json
import tempfile
import struct
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

from cavernas import GARDEN, HALL, ISLAND, NEW_MARKERS, ROOT, patch
from costa_teste import BEACH, ENTRY, candidate
from interiores_teste import (
    BUTTONS,
    FIELD,
    OLD,
    SAVE_FLAGS,
    Run,
    approach,
    campaign_maps,
    catch,
    check,
    check_area,
    check_grid,
    enter_branch,
    go_out,
    place,
    rows,
    screen,
    terrain_signature,
    transfer,
)
from interiores_teste import HALL as BEFORE
from praia_teste import lap, negative_checks, panorama
from retomar import old_entrances

MOON = dict(BEFORE, parent="beach", entrance=ENTRY)
PORT = (76, 17)
SEA = (90, 0)
COAST = (90, 2)
PATH = [("up", 5), ("right", 8), ("up", 8), ("right", 16), ("up", 19)]
BACK = {"up": "down", "right": "left"}


@contextmanager
def play(core, rom, save, tmp):
    run = Run(core, rom, save, tmp, FIELD)
    try:
        yield run
    finally:
        core.stop()


def at(run, room, xy, surf=False):
    actual = (run.location(), run.position(), bool(run.c.read8(0x02001560) & 8))
    assert actual == (room, xy, surf) and run.unlocked(), actual


def mount(run, side):
    run.press(BUTTONS[side], hold=3, wait=30)
    for _ in range(9):
        run.press(1, wait=70)
        if run.c.read8(0x02001560) & 8 and run.unlocked():
            break
    run.c.frames(120, 0)
    assert run.c.read8(0x02001560) & 8


def pier_start(run):
    # Both the original campaigns and the shorter north pier are replayable.
    data = Path(run.rom).read_bytes()
    layout = patch.ptr(data, patch.header(data, *PORT))
    grid = patch.ptr(data, layout + 12)
    assert struct.unpack_from("<II", data, layout) == (64, 60)
    arm = [struct.unpack_from("<3H", data, grid + 2 * (64*y+4)) for y in range(28)]
    if arm == [(0x32F3,)*3] * 28:
        return 2
    assert arm == [(0x112B,)*3] * 14 + [(0x32F3,)*3] * 14
    return 14


def journey(run, tmp, out, beach=BEACH):
    # Only the starting point is placed. The Swampert in the campaign save
    # knows Surf. Approach Sea000 west of the existing swimmer's sightline.
    y = pier_start(run)
    place(run, PORT, (4, y))
    at(run, PORT, (4, y))
    screen(run.c).save(out / "porto.png")
    mount(run, "left")
    at(run, PORT, (3, y), True)
    paddle(run, "up", y - 2)
    at(run, PORT, (3, 2), True)
    paddle(run, "left", 3)
    paddle(run, "up", 4)
    at(run, COAST, (1, 6), True)
    paddle(run, "left", 1)
    paddle(run, "up", 11)
    at(run, SEA, (1, 1), True)
    paddle(run, "right", 2)
    paddle(run, "up", 1)
    at(run, SEA, (3, 0), True)
    screen(run.c).save(out / "divisa-sul.png")
    paddle(run, "up", 1)
    at(run, beach, (10, 55), True)
    screen(run.c).save(out / "divisa-norte.png")
    saves = {}
    for i, (side, count) in enumerate(PATH):
        paddle(run, side, count)
        if i == 2:
            at(run, beach, (18, 42), True)
            saves["sea"] = run.save_continue(tmp / "sea.sav")
            at(run, beach, (18, 42), True)
            screen(run.c).save(out / "curva.png")
    at(run, beach, (34, 23), True)
    screen(run.c).save(out / "chegada.png")
    run.walk("up", 1)
    at(run, beach, (34, 22))
    run.c.frames(85, 0)
    saves["beach"] = run.save_continue(tmp / "beach.sav")
    at(run, beach, (34, 22))
    screen(run.c).save(out / "areia.png")
    run.walk("up", 2)
    saves["lap"] = lap(run, tmp, out, beach=beach)
    transfer(run, 64, HALL)
    at(run, HALL, (14, 19))
    screen(run.c).save(out / "vestibulo.png")
    saves["hall"] = run.save_continue(tmp / "hall.sav")
    at(run, HALL, (14, 19))
    return saves


def paddle(run, side, n):
    # A turn, a call or a random encounter can consume a button press.
    # Do not count it as a step unless the avatar actually moved.
    for _ in range(n):
        start = run.location(), run.position()
        for _ in range(4):
            run.resume_walk()
            for _ in range(6):
                run.c.frames(4, BUTTONS[side])
                if (run.location(), run.position()) != start:
                    break
            run.c.frames(24, 0)
            run.resume_walk()
            if (run.location(), run.position()) != start:
                break
        else:
            raise AssertionError(("no movement", side, start))


def back(run, out, beach=BEACH):
    at(run, beach, (34, 20))
    screen(run.c).save(out / "saida.png")
    run.walk("down", 2)
    mount(run, "down")
    at(run, beach, (34, 23), True)
    for side, count in reversed(PATH):
        paddle(run, BACK[side], count)
    at(run, beach, (10, 55), True)
    paddle(run, "down", 1)
    at(run, SEA, (3, 0), True)
    paddle(run, "left", 2)
    paddle(run, "down", 12)
    at(run, COAST, (0, 6), True)
    paddle(run, "right", 1)
    paddle(run, "down", 4)
    at(run, PORT, (0, 2), True)
    y = pier_start(run)
    paddle(run, "right", 3)
    paddle(run, "down", y - 2)
    at(run, PORT, (3, y), True)
    paddle(run, "right", 1)
    run.c.frames(100, 0)
    at(run, PORT, (4, y))
    screen(run.c).save(out / "volta.png")


def captures(run, cart, records, order, tmp, out, beach=BEACH):
    result = []
    if order[0] == 492:
        place(run, ISLAND, (20, 18))
        screen(run.c).save(out / "ilha.png")
        transfer(run, 64, GARDEN)
        screen(run.c).save(out / "jardim.png")
    for index, dex in enumerate(order):
        row = records[dex]
        steps = enter_branch(run, cart, row) if dex != 492 else None
        if dex == 492:
            approach(run, cart, row)
        catch(run, row, out, SAVE_FLAGS[dex])
        digest = run.save_continue(tmp / "caught.sav")
        check_grid(run, cart, row["room"])
        assert 1 not in run.visible()
        for i, other in enumerate(order):
            assert run.flag(SAVE_FLAGS[other]) == (i <= index)
        returned = go_out(run, cart, row)
        print(order, dex, "caught, reloaded, returned", returned, flush=True)
        result.append(
            {
                "dex": dex,
                "steps_in_hall": steps,
                "save_sha256": digest,
                "returned": returned,
            }
        )
    if dex != 492:
        outside = go_out(run, cart, MOON)
        back(run, out, beach=beach)
    else:
        outside = returned
        at(run, ISLAND, (20, 18))
        screen(run.c).save(out / "saida-ilha.png")
    run.c.frames(120, 0)
    marker = check_area(run, dex, NEW_MARKERS[dex], out)
    return {"captures": result, "outside": outside, "area_dex": dex, "area": marker}


def old_rooms(core, rom, cart, records, ed, tmp, beach=BEACH):
    manifest = json.loads((OLD / (ed + ".json")).read_text())
    checked = []
    with ZipFile(OLD / (ed + ".zip")) as archive:
        for case in manifest["cases"]:
            dex = case["dex"]
            row = records[dex]
            data = archive.read(case["save"])
            assert len(data) == 131072 and sha256(data).hexdigest() == case["sha256"]
            save = tmp / "legacy.sav"
            save.write_bytes(data)
            with play(core, rom, save, tmp) as run:
                for reload in (False, True):
                    if reload:
                        run.save_continue(tmp / "again.sav")
                    at(
                        run,
                        cart.map_ids[cart.symbols[row["room"]]],
                        tuple(case["position"]),
                    )
                    assert run.flag(SAVE_FLAGS[dex]) and 1 not in run.visible()
                    tiles = check_grid(run, cart, row["room"])
                returned = go_out(run, cart, row)
                if dex != 492:
                    assert returned == tuple(case["returned"])
                    outside = go_out(run, cart, MOON)
                    at(run, beach, (34, 20))
                else:
                    outside = returned
                    at(run, ISLAND, (20, 18))
                checked.append(
                    {
                        "dex": dex,
                        "save_sha256": case["sha256"],
                        "tiles_per_continue": tiles,
                        "returned": returned,
                        "exterior": outside,
                    }
                )
                print(ed, dex, "legacy", returned, outside, flush=True)
    assert {case["dex"] for case in checked} == set(records)
    return checked


def maps(data, parent, beach=BEACH):
    records = {
        row["national_dex"]: row for row in rows() if row["national_dex"] in SAVE_FLAGS
    }
    assert set(records) == set(NEW_MARKERS)
    cart = campaign_maps(data, records.values())
    old = campaign_maps(parent, records.values())
    sizes = {}
    for name in [MOON["room"], *(row["room"] for row in records.values())]:
        signature = terrain_signature(cart, name)
        assert signature == terrain_signature(old, name)
        sizes[name] = len(signature)
    addr = patch.BASE + patch.header(data, *beach)
    cart.symbols["beach"] = addr
    cart.map_ids[addr] = beach
    records[492].update(parent="exterior", entrance=(20, 17))
    return records, cart, sizes


def border(core, parent, rom, high, tmp, out, beach=BEACH):
    result = []
    save = tmp / "seam.sav"
    for x in range(1, 7):
        with play(core, parent, high, tmp) as run:
            place(run, SEA, (x, 0))
            at(run, SEA, (x, 0), True)
            digest = run.save_continue(save)
        with play(core, rom, save, tmp) as run:
            at(run, SEA, (x, 0), True)
            paddle(run, "up", 1)
            at(run, beach, (x + 7, 55), True)
            if x == 3:
                screen(run.c).save(out / "divisa-legado.png")
            paddle(run, "down", 1)
            at(run, SEA, (x, 0), True)
            result.append({"x": x, "sha256": digest})
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=["Normal", "Hard"])
    for name in ["rom", "bridge", "output"]:
        p.add_argument(name, type=Path)
    args = p.parse_args()
    ed = args.edition
    out = args.output / ed
    out.mkdir(parents=True, exist_ok=True)
    parent = args.rom.read_bytes()
    data = candidate(parent, ed)
    exercise(args, out, parent, data)


def exercise(args, out, parent, data, beach=BEACH):
    ed = args.edition
    records, cart, sizes = maps(data, parent, beach=beach)
    core = ctypes.CDLL(str(args.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    folder = ROOT / "Aqui/provas-ia2-gen1-4/24-insignias"
    high = folder / (ed.lower() + "-24-insignias.sav")
    low = folder / (ed.lower() + "-23-norman.sav")
    result = {
        "edition": ed,
        "base_sha256": sha256(parent).hexdigest(),
        "private_sha256": sha256(data).hexdigest(),
        "terrain_checked": sizes,
        "paths": [],
    }
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        rom = tmp / (ed + ".gba")
        rom.write_bytes(data)
        result["beach"] = negative_checks(data, beach=beach)
        with play(core, rom, high, tmp) as run:
            panorama(run, out, beach=beach)
        for order in [(488, 491), (491, 488), (492,)]:
            print(ed, "order", order, flush=True)
            with play(
                core, rom, tmp / "hall.sav" if order[0] == 491 else high, tmp
            ) as run:
                try:
                    if order[0] == 488:
                        result["surf_saves"] = journey(run, tmp, out, beach=beach)
                    result["paths"].append(
                        captures(run, cart, records, order, tmp, out, beach=beach)
                    )
                except Exception:
                    screen(run.c).save(out / "error.png")
                    print(run.location(), run.position(), run.unlocked(), flush=True)
                    raise
        result["cerulean"] = old_entrances(
            core, args.rom.resolve(), rom, cart, ed, high, tmp, out, play
        )
        result["old_border"] = border(
            core, args.rom.resolve(), rom, high, tmp, out, beach=beach
        )
        result["legacy"] = old_rooms(core, rom, cart, records, ed, tmp, beach=beach)
        result["locked"] = {
            dex: check(core, cart, rom, low, tmp, row, False)
            for dex, row in records.items()
        }
    (out / "resultado.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    )


if __name__ == "__main__":
    main()
