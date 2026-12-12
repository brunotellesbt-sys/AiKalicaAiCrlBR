"""Check both capture orders and the six legacy chamber saves on the #183 campaign."""

import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile
from zipfile import ZipFile

from saves_lavender import SAVE_FLAGS
from testar import (
    BUTTONS,
    ChamberMaps,
    FIELD,
    PACKAGE,
    ROOT,
    Run,
    approach,
    catch,
    check,
    check_area,
    enter_and_approach,
    go_out,
    occupied,
    patch,
    path_to,
    place,
    rows,
    screen,
    terrain_signature,
    transfer,
)

sys.path.insert(0, str(PACKAGE))
import interiores

OLD = Path(__file__).resolve().parent / "antes-de-lavender"
HALL = dict(
    room="JourneySanctuaryEclipse", parent="exterior", exit=(14, 19), entrance=(20, 17)
)
EXTERIOR = (92, 36)
MARKERS = {488: (182, 72), 491: (182, 72), 492: (68, 14)}


def grid_differences(run, cart, name):
    # SaveBlock1.mapView may replace part of the freshly loaded grid.
    width, height, expected = cart.terrain(name)
    stride = run.c.read32(0x03002610)
    grid = run.c.read32(0x03002618)
    assert stride == width + 15
    for y in range(height):
        for x in range(width):
            tile = run.c.read16(grid + 2 * ((y + 7) * stride + x + 7))
            if tile != expected[y * width + x]:
                yield x, y, tile


def check_grid(run, cart, name):
    mismatch = next(grid_differences(run, cart, name), None)
    assert mismatch is None, (name, mismatch)
    width, height, _ = cart.terrain(name)
    if name == "JourneyLegendRoom0492":
        assert run.c.read8(run.c.read32(0x030052CC) + 0x2E) == 0
    return width * height


def campaign_maps(data, rows):
    cart = ChamberMaps(data, rows)
    address = patch.BASE + patch.header(data, *EXTERIOR)
    cart.symbols["exterior"] = address
    cart.map_ids[address] = EXTERIOR
    return cart


def open_hall(run, out):
    place(run, EXTERIOR, (20, 18))
    transfer(run, BUTTONS["up"], interiores.HALL)
    assert run.unlocked()
    screen(run.c).save(out / "vestibulo.png")


def enter_branch(run, cart, row):
    door = tuple(row["entrance"])
    path = path_to(
        cart.terrain(row["parent"]),
        run.position(),
        door,
        occupied(cart, row["parent"]) - {door},
    )
    for button in path[:-1]:
        run.walk(button, 1)
    transfer(run, BUTTONS[path[-1]], cart.map_ids[cart.symbols[row["room"]]])
    approach(run, cart, row)
    return len(path)


def legacy(core, rom, cart, records, edition, tmp):
    manifest = json.loads((OLD / (edition + ".json")).read_text())
    checked = []
    with ZipFile(OLD / (edition + ".zip")) as archive:
        assert len(archive.namelist()) == len(manifest["cases"]) == 3
        for case in manifest["cases"]:
            dex = case["dex"]
            row = records[dex]
            data = archive.read(case["save"])
            assert len(data) == 131072 and sha256(data).hexdigest() == case["sha256"]
            save = tmp / case["save"]
            save.write_bytes(data)
            run = Run(core, rom, save, tmp, FIELD)
            try:
                assert run.location() == cart.map_ids[cart.symbols[row["room"]]]
                assert run.position() == tuple(case["position"])
                assert run.flag(SAVE_FLAGS[dex]) and 1 not in run.visible()
                check_grid(run, cart, row["room"])
                run.save_continue(tmp / "again.sav")
                tiles = check_grid(run, cart, row["room"])
                assert run.flag(SAVE_FLAGS[dex]) and 1 not in run.visible()
                returned = go_out(run, cart, row)
                assert returned == tuple(case["returned"])
                exterior = go_out(run, cart, HALL) if dex != 492 else returned
                checked.append(
                    dict(
                        dex=dex,
                        save_sha256=case["sha256"],
                        tiles_per_continue=tiles,
                        returned=returned,
                        exterior=exterior,
                    )
                )
                print(edition, dex, "legacy", returned, exterior, flush=True)
            finally:
                core.stop()
    assert {case["dex"] for case in checked} == set(records)
    return checked


def capture_order(core, rom, battery, cart, records, order, tmp, out):
    run = Run(core, rom, battery, tmp, FIELD)
    result = []
    try:
        if order[0] != 492:
            open_hall(run, out)
        for i, dex in enumerate(order):
            row = records[dex]
            if dex == 492:
                enter_and_approach(run, cart, row, (5, 7))
                steps = None
            else:
                steps = enter_branch(run, cart, row)
            catch(run, row, out, SAVE_FLAGS[dex])
            save_hash = run.save_continue(tmp / "caught.sav")
            check_grid(run, cart, row["room"])
            assert 1 not in run.visible()
            for j, other in enumerate(order):
                assert run.flag(SAVE_FLAGS[other]) == (j <= i)
            returned = go_out(run, cart, row)
            result.append(
                dict(
                    dex=dex,
                    steps_in_hall=steps,
                    save_sha256=save_hash,
                    returned=returned,
                )
            )
            print(order, dex, "capture and Continue", returned, flush=True)
        outside = go_out(run, cart, HALL) if order[0] != 492 else returned
        # Each species ends one of the three walks. Check AREA after leaving the cave.
        run.c.frames(120, 0)
        marker = check_area(run, dex, MARKERS[dex], out)
        return dict(captures=result, outside=outside, area_dex=dex, area=marker)
    finally:
        core.stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", choices=["Normal", "Hard"])
    for name in ("parent", "rom", "bridge", "out"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--campanha-v11", action="store_true")
    args = parser.parse_args()
    edition = args.edition
    data = args.rom.read_bytes()
    parent = args.parent.read_bytes()
    if args.campanha_v11:
        manifest = PACKAGE.parent / "gen1-4-campaign-v11/validation.json"
        version = json.loads(manifest.read_bytes())[edition]
        assert sha256(parent).hexdigest() == version["campaign_183_sha256"]
        assert sha256(data).hexdigest() == version["rom_sha256"]
    else:
        assert data == interiores.build(parent, edition)
    records = {
        row["national_dex"]: row for row in rows() if row["national_dex"] in SAVE_FLAGS
    }
    assert set(records) == set(SAVE_FLAGS)
    cart = campaign_maps(data, records.values())
    previous = ChamberMaps(parent, records.values())
    sizes = {}
    for name in [HALL["room"], *(r["room"] for r in records.values())]:
        current = terrain_signature(cart, name)
        assert current == terrain_signature(previous, name)
        assert cart.warps(name) == previous.warps(name)
        sizes[name] = len(current)
    core = ctypes.CDLL(str(args.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    folder = ROOT / "Aqui/provas-ia2-gen1-4/24-insignias"
    low = folder / (edition.lower() + "-23-norman.sav")
    high = folder / (edition.lower() + "-24-insignias.sav")
    args.out.mkdir(parents=True, exist_ok=True)
    rom = args.rom.resolve()
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        gates = {
            dex: check(core, cart, rom, low, tmp, row, False)
            for dex, row in records.items()
        }
        print(edition, "gates", gates, flush=True)
        old = legacy(core, rom, cart, records, edition, tmp)
        paths = [
            capture_order(core, rom, high, cart, records, order, tmp, args.out)
            for order in [(488, 491), (491, 488), (492,)]
        ]
    summary = dict(
        edition=edition,
        parent_sha256=sha256(parent).hexdigest(),
        rom_sha256=sha256(data).hexdigest(),
        terrain_checked=sizes,
        locked=gates,
        legacy=old,
        paths=paths,
    )
    (args.out / "resultado.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n"
    )


if __name__ == "__main__":
    main()
