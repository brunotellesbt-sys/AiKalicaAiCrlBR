"""Continue an old battery at the staircase, walk to every chamber and return."""

import json
import struct
import tempfile
from hashlib import sha256
from pathlib import Path

# isort: off
from salas import HALLS, play, place, screen, settings
from fachadas import pointer, header
from teste import BUTTONS, at, campaign_maps, check_grid, go_out, rows, transfer
from percursos import DIRECTIONS, occupied, path_to
# isort: on


def walk(run, cart, room, dest, warp=None):
    path = path_to(
        cart.terrain(room), run.position(), dest, occupied(cart, room) - {dest}
    )
    for direction in path if warp is None else path[:-1]:
        run.walk(direction, 1)
    if warp is None:
        assert run.position() == dest
    else:
        transfer(run, BUTTONS[path[-1]], warp)
    return len(path)


def visit(run, cart, case, base):
    name = case["room"]
    room = cart.map_ids[cart.symbols[name]]
    hall = case["parent"]
    steps = walk(run, cart, hall, tuple(case["entrance"]), room)
    entry = run.position()
    assert run.unlocked()
    screen(run.c).save(base / f"{case['national_dex']}-chegada.png")
    # Leave the arrival tile by one step before returning to the same door.
    if entry == tuple(case["exit"]):
        floor = cart.terrain(name)
        avoid = occupied(cart, name)
        for dx, dy, direction in DIRECTIONS:
            p = (entry[0] + dx, entry[1] + dy)
            if p in avoid:
                continue
            try:
                route = path_to(floor, entry, p, avoid)
            except ValueError:
                continue
            if len(route) == 1:
                run.walk(direction, 1)
                assert run.position() == p
                break
        else:
            raise AssertionError(("no adjacent step", case))
    back = go_out(run, cart, case)
    check_grid(run, cart, hall)
    return {
        "room": room,
        "slot": case["national_dex"],
        "steps": steps,
        "entry": entry,
        "return": back,
    }


def test(a, data, cart, n, items, base, tmp):
    room = (83, n)
    name = items[0]["parent"]
    loc = (13, 19)
    save = tmp / "old.sav"
    with play(a.core, a.old, a.save, tmp) as run:
        place(run, room, loc)
        at(run, room, loc)
        old = run.save_continue(save)
        at(run, room, loc)
        visible = run.visible()
        screen(run.c).save(base / f"{n:02}-anterior.png")
    with play(a.core, a.rom, save, tmp) as run:
        try:
            at(run, room, loc)
            assert visible == run.visible()
            assert check_grid(run, cart, name) == 484
            screen(run.c).save(base / f"{n:02}-continue.png")
            log = []
            for case in items:
                log.append(visit(run, cart, case, base))
            walk(run, cart, name, loc)
            new = run.save_continue(tmp / "new.sav")
            at(run, room, loc)
            assert visible == run.visible()
            assert check_grid(run, cart, name) == 484
            events = pointer(data, header(data, room) + 4)
            x, y, _, _, m, g = struct.unpack_from(
                "<HHBBBB", data, pointer(data, events + 8)
            )
            assert (x, y) == (14, 19)
            transfer(run, 16, (g, m))
            exit_pos = run.position()
            assert run.unlocked()
            screen(run.c).save(base / f"{n:02}-fora.png")
            transfer(run, 64, room)
            at(run, room, (14, 19))
            check_grid(run, cart, name)
            run.walk("left", 1)
            at(run, room, loc)
            return {
                "room": room,
                "name": name,
                "old_sha256": old,
                "save_sha256": new,
                "outside": (g, m),
                "exit": exit_pos,
                "branches": log,
            }
        except Exception:
            print(
                "failure",
                room,
                run.location(),
                run.position(),
                run.unlocked(),
                flush=True,
            )
            screen(run.c).save(tmp.parent / f"ia4-vestibulo-{a.ed}-error.png")
            raise


def main():
    a = settings()
    data = a.rom.read_bytes()
    subset = [r for r in rows() if r["parent"].startswith("JourneySanctuary")]
    assert len(subset) == 41
    cart = campaign_maps(data, subset)
    out = a.out / "rotas"
    out.mkdir(exist_ok=True)
    for n in HALLS:
        if a.only and n not in a.only:
            continue
        items = [
            r for r in subset if cart.map_ids[cart.symbols[r["parent"]]] == (83, n)
        ]
        with tempfile.TemporaryDirectory() as td:
            report = test(a, data, cart, n, items, out, Path(td))
        report.update(rom_sha256=sha256(data).hexdigest())
        (out / f"{n:02}.json").write_text(json.dumps(report, indent=2) + "\n")
        print(a.ed, n, len(items), report["exit"], flush=True)


if __name__ == "__main__":
    main()
