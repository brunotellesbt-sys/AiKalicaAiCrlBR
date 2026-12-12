"""Walk, capture, save and reload the two relocated encounters in mGBA."""

import argparse
import ctypes
import csv
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[4]
sys.path[:0] = [
    str(ROOT / "Aqui/ia5-camaras-e-treino"),
    str(Path(__file__).resolve().parents[1] / "estojo"),
]
from validar import capture as screen
from auditar import Cartridge, rows
from encontros import check
from percursos import (
    BUTTONS,
    DIRECTIONS,
    Run,
    occupied,
    path_to,
    place,
    transfer,
    visit,
)

PACKAGE = ROOT / "mods/hoenn/gen1-4-fiery-victory"
spec = importlib.util.spec_from_file_location("chamber_patch", PACKAGE / "build.py")
patch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(patch)
FLAGS = {385: 0x1B2B, 485: 0x1AEA}
FIELD = 0x081A7A31
BATTLE = 0x080853FD
ACTION = "e870a386462bc516d2c970b3b36925c8e8e672fa88c8c828423b77e779e3b556"
BAG = 0x08169C4D
BAG_POCKET = 0x02006BA4 + 5


class ChamberMaps(Cartridge):
    def __init__(self, data, chambers):
        self.rom = data
        self.symbols = {
            "JourneySanctuary_385": 0x083EBBAC,
            "JourneySanctuary_485": 0x083EA3D6,
            "JourneySanctuary_LockedText": 0x083E995F,
        }
        self.map_ids = {}
        with (ROOT / "Aqui/ia5-camaras-e-treino/camaras.tsv").open() as table:
            by_dex = {int(r["dex"]): r for r in csv.DictReader(table, delimiter="\t")}
        for row in chambers:
            record = by_dex[row["national_dex"]]
            for name, indices in (
                (row["room"], record["id_sala"]),
                (row["parent"], record["id_entrada"]),
            ):
                group, number = map(int, indices.split("."))
                addr = patch.BASE + patch.header(data, group, number)
                self.symbols[name] = addr
                self.map_ids[addr] = (group, number)


def fingerprint(run, box):
    return hashlib.sha256(screen(run.c).crop(box).tobytes()).hexdigest()


def stock_ball(run):
    # Supply one Master Ball in an otherwise empty ball pocket on this test copy.
    c = run.c
    save = c.read32(0x030052CC)
    key = c.read16(c.read32(0x030052D0) + 0xB4)
    for slot in range(27):
        addr = save + 0x1090 + 4 * slot
        c.write16(addr, 4 if slot == 0 else 0)
        c.write16(addr + 2, key ^ (1 if slot == 0 else 0))


def catch(run, row, out, flag):
    dex = row["national_dex"]
    assert not run.flag(flag) and 1 in run.visible()
    stock_ball(run)
    run.press(64, hold=2, wait=30)
    screen(run.c).save(out / (str(dex) + "-sala.png"))
    run.press(1, wait=160)
    for _ in range(100):
        if (
            run.c.read32(0x030067D8) == BATTLE
            and fingerprint(run, (154, 126, 233, 151)) == ACTION
        ):
            break
        run.press(1, wait=55)
    else:
        raise AssertionError(("Battle menu", dex))
    assert run.c.read16(0x02000460) == dex
    screen(run.c).save(out / (str(dex) + "-encontro.png"))
    run.press(16, wait=15)
    run.press(1, wait=200)
    assert run.c.read32(0x030067D8) == BAG
    for _ in range(6):
        if run.c.read8(BAG_POCKET) == 1:
            break
        run.press(16, wait=150)
    else:
        raise AssertionError("Ball pocket")
    for _ in range(3):
        run.press(64, wait=30)
    run.press(1, wait=110)
    run.press(1, wait=760)
    for _ in range(3):
        run.press(1, wait=210)
    for _ in range(10):
        run.press(2, wait=160)
    for _ in range(12):
        if run.unlocked() and run.flag(flag):
            break
        run.press(1, wait=200)
        run.press(2, wait=120)
    assert run.unlocked() and run.flag(flag) and run.c.read8(0x02000148) == 7, (
        dex,
        run.c.read8(0x02000148),
    )
    s = run.c.read32(0x030052CC)
    assert all(run.c.read16(s + 0x1090 + 4 * i) != 4 for i in range(27))


def enter_and_approach(run, cart, row, start):
    parent = cart.map_ids[cart.symbols[row["parent"]]]
    rid = cart.map_ids[cart.symbols[row["room"]]]
    place(run, parent, start)
    direction = next(
        key
        for dx, dy, key in DIRECTIONS
        if (start[0] + dx, start[1] + dy) == tuple(row["entrance"])
    )
    transfer(run, BUTTONS[direction], rid)
    approach(run, cart, row)


def approach(run, cart, row):
    rid = cart.map_ids[cart.symbols[row["room"]]]
    x, y = row["position"]
    near = (x, y + 1)
    obstacles = occupied(cart, row["room"])
    for key in path_to(cart.terrain(row["room"]), run.position(), near, obstacles):
        run.walk(key, 1)
    assert run.location() == rid and run.position() == near


def go_out(run, cart, row):
    rid = cart.map_ids[cart.symbols[row["room"]]]
    pid = cart.map_ids[cart.symbols[row["parent"]]]
    floor = cart.terrain(row["room"])
    door = tuple(row["exit"])
    path = path_to(floor, run.position(), door, occupied(cart, row["room"]) - {door})
    for button in path[:-1]:
        run.walk(button, 1)
    # An arrow can face away from the last step. Stop on its tile before
    # pressing the exit direction, especially when approaching from the side.
    before = run.position()
    for _ in range(8):
        run.c.frames(3, BUTTONS[path[-1]])
        if run.position() != before:
            break
    run.c.frames(170, 0)
    if run.location() == rid:
        assert run.position() == door, (rid, before, run.position(), door)
        layout = cart.word(cart.symbols[row["room"]])
        tile = floor[2][door[1] * floor[0] + door[0]] & 1023
        tileset = cart.word(layout + (16 if tile < 512 else 20))
        attrib = cart.word(tileset + 16) - patch.BASE + 2 * (tile % 512)
        behavior = struct.unpack_from("<H", cart.rom, attrib)[0] & 255
        transfer(run, {0x62: 16, 0x63: 32, 0x64: 64, 0x65: 128}[behavior], pid)
    assert run.location() == pid and run.unlocked()
    assert (
        max(abs(a - b) for a, b in zip(run.position(), row["entrance"], strict=True))
        <= 1
    )
    return run.position()


def check_area(run, dex, expected, out):
    core = run.c
    run.press(8, wait=100)
    actions = [core.read8(0x0203AEA0 + i) for i in range(core.read8(0x0203AEAE))]
    target = next(
        i
        for i, action in enumerate(actions)
        if core.read32(0x09091950 + 8 * action + 4) & ~1 == 0x0821E270
    )
    for _ in range(len(actions)):
        if core.read8(0x0203AE9C) == target:
            break
        run.press(128)
    assert core.read8(0x0203AE9C) == target
    run.press(1, wait=400)
    view = core.read32(0x02036580)
    assert view
    # Scroll the actual list and select the newly caught species through the menu.
    for _ in range(14000):
        index = core.read16(view + 0x100A)
        species = core.read16(view + 4 * index)
        if species == dex:
            break
        core.frames(1, 128 if species < dex else 64)
    else:
        raise AssertionError(("Dex list", dex, index, species))
    core.frames(70, 0)
    row = view + 4 * core.read16(view + 0x100A)
    assert core.read16(row) == dex and core.read16(row + 2) & 1
    for _ in range(15):
        run.press(1, wait=50)
        state = core.read32(0x02009A74)
        if state:
            break
    core.frames(100, 0)
    assert state and core.read16(state + 4) == dex and core.read8(state + 38) == 1
    sprite = 0x02039D50 + 68 * core.read8(state + 6)
    marker = (core.read16(sprite + 32) - 8, core.read16(sprite + 34) - 24)
    assert marker == expected, (dex, marker, expected)
    screen(core).save(out / (str(dex) + "-area.png"))
    return marker


def check_loaded_floor(run, cart, name):
    # Old saves cache a rectangle of block numbers from the previous tileset.
    width, height, tiles = cart.terrain(name)
    stride = run.c.read32(0x03002610)
    grid = run.c.read32(0x03002618)
    assert stride == width + 15
    for y in range(height):
        for x in range(width):
            tile = run.c.read16(grid + 2 * ((y + 7) * stride + x + 7))
            assert tile == tiles[y * width + x], (name, x, y, tile)
    return width * height


def terrain_signature(cart, room):
    width, height, tiles = cart.terrain(room)
    layout = cart.word(cart.symbols[room])
    assert cart.rom[layout - patch.BASE + 24] == 0
    attrs = [
        cart.word(cart.word(layout + offset) + 16) - patch.BASE for offset in (16, 20)
    ]
    # Includes elevation, collision, behavior, encounter type and drawing layer.
    return [
        (
            block & 0xFC00,
            struct.unpack_from(
                "<H", cart.rom, attrs[(block & 1023) // 512] + 2 * (block % 512)
            )[0],
        )
        for block in tiles
    ]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=patch.PARENTS)
    for key in ("parent", "candidate", "bridge", "output"):
        p.add_argument(key, type=Path)
    p.add_argument("--campanha-v11", action="store_true")
    a = p.parse_args()
    parent = patch.from_public(a.parent.read_bytes())
    data = a.candidate.read_bytes()
    assert hashlib.sha256(parent).hexdigest() in patch.PARENTS[a.edition]
    chambers = patch.build(parent)
    if a.campanha_v11:
        manifest = ROOT / "mods/hoenn/gen1-4-campaign-v11/validation.json"
        assert hashlib.sha256(data).hexdigest() == json.loads(manifest.read_bytes())[a.edition]["rom_sha256"]
        # The #184 palette and layout pointers supersede some of the #177 bytes.
        sys.path.insert(0, str(ROOT / "tools/hoenn"))
        from build_gen1_4_rival_team_fix import apply_release
        rooms = json.loads((PACKAGE / "interiores.json").read_bytes())[a.edition]
        reference = apply_release(a.parent.read_bytes(), PACKAGE.name, rooms["patch"],
                                  rooms["patch_sha256"], rooms["rom_sha256"])
        # Chamber layouts, doors and graphics must survive the AREA / migration patches.
        assert all(reference[i] == data[i] for i, (x, y) in enumerate(zip(parent, chambers, strict=True)) if x != y)
    else:
        assert data == chambers
    chamber_rows = [r for r in rows() if r["national_dex"] in FLAGS]
    cart = ChamberMaps(data, chamber_rows)
    old_cart = ChamberMaps(parent, chamber_rows)
    for row in chamber_rows:
        assert cart.terrain(row["parent"]) == old_cart.terrain(row["parent"])
        assert terrain_signature(cart, row["room"]) == terrain_signature(
            old_cart, row["room"]
        )

    saves = ROOT / "Aqui/provas-ia2-gen1-4/24-insignias"
    low, high = [
        saves / (a.edition.lower() + "-" + stage + ".sav")
        for stage in ("23-norman", "24-insignias")
    ]
    c = ctypes.CDLL(str(a.bridge.resolve()))
    c.image.restype = ctypes.c_void_p
    a.output.mkdir(parents=True, exist_ok=True)
    cases = []
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        previous_rom = tmp / "anterior.gba"
        previous_rom.write_bytes(parent)
        for row, other in zip(chamber_rows, reversed(chamber_rows), strict=True):
            new = dict(
                row,
                parent=other["parent"],
                parent_warp=other["parent_warp"],
                entrance=other["entrance"],
            )
            dex = row["national_dex"]
            flag = FLAGS[dex]
            gate = check(c, cart, a.candidate.resolve(), low, tmp, new, False)
            # Produce a real old-version interior save with the captured flag,
            # then open it on the candidate and use its new physical exit.
            for legacy in (True, False):
                run = Run(
                    c,
                    (previous_rom if legacy else a.candidate).resolve(),
                    high,
                    tmp,
                    FIELD,
                )
                try:
                    if not legacy:
                        walked = visit(run, cart, new)
                    rid = cart.map_ids[cart.symbols[new["room"]]]
                    x, y = new["position"]
                    if legacy:
                        place(run, rid, (x, y + 1))
                    else:
                        enter_and_approach(run, cart, new, walked["partida"])
                    images = tmp if legacy else a.output
                    catch(run, new, images, flag)
                    save = tmp / ("previous.sav" if legacy else "captured.sav")
                    battery_hash = run.save_continue(save)
                    assert run.flag(flag) and 1 not in run.visible()
                finally:
                    c.stop()
                run = Run(c, a.candidate.resolve(), save, tmp, FIELD)
                try:
                    assert run.location() == rid and run.position() == (x, y + 1)
                    assert run.flag(flag) and 1 not in run.visible()
                    if a.campanha_v11:
                        assert run.var(0x40DC) == 11
                        checked_tiles = check_loaded_floor(run, cart, new["room"])
                        if legacy:
                            run.save_continue(tmp / "converted.sav")
                            assert run.flag(flag) and 1 not in run.visible()
                            check_loaded_floor(run, cart, new["room"])
                    returned = go_out(run, cart, new)
                    if legacy:
                        old = dict(
                            battery_sha256=battery_hash,
                            returned=returned,
                            capture_preserved=True,
                        )
                    else:
                        marker = check_area(
                            run, dex, (138, 94) if dex == 385 else (48, 75), a.output
                        )
                finally:
                    c.stop()
            cases.append(
                dict(
                    dex=dex,
                    gate=gate,
                    walked=walked,
                    caught=True,
                    terrain_tiles_verified=len(terrain_signature(cart, row["room"])),
                    area_marker=marker,
                    actor_absent_after_continue=True,
                    battery_sha256=battery_hash,
                    returned=returned,
                    previous_save=old,
                )
            )
            if a.campanha_v11:
                cases[-1]["loaded_tiles_after_both_continues"] = checked_tiles
            print(a.edition, dex, "captured, returned, migrated", flush=True)
    (a.output / "resultado.json").write_text(
        json.dumps(
            dict(
                edition=a.edition,
                parent_sha256=hashlib.sha256(parent).hexdigest(),
                rom_sha256=hashlib.sha256(data).hexdigest(),
                cases=cases,
            ),
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
