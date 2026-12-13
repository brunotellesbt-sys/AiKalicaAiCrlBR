"""Open #220 saves on the campaign, then save, reboot and leave by controller."""

import json
import struct
from hashlib import sha256

from transferir import BEACH, SEA

# isort: split
from cavernas import GARDEN, HALL, ISLAND, patch
from test_lavender_save_migration import latest_save_block
from teste import MOON, at, check_grid, go_out, paddle, place, play, screen, transfer

FLAGS = slice(0x1E30, 0x2198)
POSITIONS = {
    "praia": (34, 20),
    "noroeste": (29, 11),
    "nordeste": (39, 11),
    "saida": (34, 20),
    "curva": (34, 42),
}


def tile(core, x, y):
    stride = core.read32(0x03002610)
    return core.read16(core.read32(0x03002618) + 2 * ((y + 7) * stride + x + 7))


def inputs(ed, proof, pairs):
    path = ed + "/"
    meta = json.loads(proof.read(path + "percurso.json"))
    cases = json.loads(pairs.read(ed + ".json"))["cases"]
    for name, xy in POSITIONS.items():
        raw = proof.read(path + name + ".sav")
        assert sha256(raw).hexdigest() == meta["files"][name + ".sav"]
        yield name, raw, BEACH, xy, 13
    for x, case in enumerate(cases, 1):
        for v in (12, 13):
            file = f"v{v}-{x}.sav"
            raw = proof.read(path + file)
            assert sha256(raw).hexdigest() == meta["files"][file]
            yield file[:-4], raw, SEA, (x, 0), v
        for key, title in [("public", "campanha"), ("private", "praia")]:
            raw = pairs.read(f"{path}{x}-{title}.sav")
            assert sha256(raw).hexdigest() == case[key]
            if key == "public":
                yield f"215-{x}", raw, SEA, (x, 0), 12
            else:
                yield f"praia-{x}", raw, BEACH, (x + 7, 55), 13


def reopen(core, rom, cart, ed, tmp, out, proof, pairs, *, target_version=None):
    report = {}
    for label, raw, room, xy, version in inputs(ed, proof, pairs):
        print(ed, label, flush=True)
        old = latest_save_block(raw)
        assert struct.unpack_from("<hhBB", old) == (*xy, *room)
        assert struct.unpack_from("<H", old, 0x2198 + 2 * 0xDC)[0] == version
        save = tmp / "ia3.sav"
        save.write_bytes(raw)
        with play(core, rom, save, tmp) as run:
            x, y = xy
            surf = room == SEA or y >= 23
            for repeat in (False, True):
                if repeat:
                    digest = run.save_continue(save)
                    assert latest_save_block(save.read_bytes())[FLAGS] == old[FLAGS]
                at(run, room, xy, surf)
                assert run.var(0x40DC) == (version if target_version is None else target_version)
                layout = patch.ptr(cart.rom, patch.header(cart.rom, *room))
                assert core.read32(0x02001AA0) == patch.BASE + layout
                if room == BEACH:
                    assert check_grid(run, cart, "beach") == 2968
                else:
                    assert tile(core, x, -1) == 0x112B
            if label in POSITIONS:
                screen(core).save(out / (label + "-continue.png"))
                if y == 42:
                    paddle(run, "up", 20)
                    at(run, BEACH, (34, 22))
                    run.walk("up", 2)
                elif y == 11:
                    run.walk("down", 1)
                    run.walk("left" if x == 29 else "right", 1)
                    run.walk("down", 8)
                    run.walk("right" if x == 29 else "left", 6)
                at(run, BEACH, (34, 20))
                transfer(run, 64, HALL)
                at(run, HALL, (14, 19))
                run.walk("left", 1)
                go_out(run, cart, MOON)
                at(run, BEACH, (34, 20))
            elif room == SEA:
                paddle(run, "up", 1)
                at(run, BEACH, (x + 7, 55), True)
                paddle(run, "down", 1)
                at(run, SEA, xy, True)
            else:
                paddle(run, "down", 1)
                at(run, SEA, (x - 7, 0), True)
                paddle(run, "up", 1)
                at(run, BEACH, xy, True)
            report[label] = {
                "input_sha256": sha256(raw).hexdigest(),
                "saved_sha256": digest,
                "flags_sha256": sha256(old[FLAGS]).hexdigest(),
                "version": version,
                "after": run.var(0x40DC),
                "room": room,
                "position": xy,
                "returned": [run.location(), run.position()],
            }
    assert len(report) == 29
    return report


def old_doors(core, original, rom, cart, garden, high, tmp, out):
    old = tmp / "island.sav"
    hall = tmp / "hall.sav"
    with play(core, original, high, tmp) as run:
        place(run, ISLAND, (20, 18))
        result = {"island": run.save_continue(old)}
        transfer(run, 64, HALL)
        at(run, HALL, (14, 19))
        run.walk("left", 1)
        result["hall"] = run.save_continue(hall)
        transfer(run, 16, ISLAND)
        at(run, ISLAND, (20, 18))
    with play(core, rom, hall, tmp) as run:
        at(run, HALL, (13, 19))
        assert check_grid(run, cart, MOON["room"]) == 484
        screen(core).save(out / "antigo-vestibulo.png")
        go_out(run, cart, MOON)
        at(run, BEACH, (34, 20))
        core.frames(120, 0)
        result["moon"] = run.save_continue(tmp / "moon.sav")
        at(run, BEACH, (34, 20))
        transfer(run, 64, HALL)
        at(run, HALL, (14, 19))
    with play(core, rom, old, tmp) as run:
        at(run, ISLAND, (20, 18))
        transfer(run, 64, GARDEN)
        at(run, GARDEN, (5, 4))
        core.frames(120, 0)
        result["garden"] = run.save_continue(tmp / "garden.sav")
        at(run, GARDEN, (5, 4))
        run.walk("left", 1)
        go_out(run, cart, garden)
        at(run, ISLAND, (20, 18))
    return result


def areas(core, rom, ed, tmp, out):
    """Read the actual marker in both zooms. Wait for its blink to inspect the shore."""
    from zipfile import ZipFile

    from cavernas import NEW_MARKERS
    from margem import EAST, ZOOM
    from teste import OLD, check_area

    results = {}
    with ZipFile(OLD / (ed + ".zip")) as archive:
        for dex, xy in NEW_MARKERS.items():
            save = tmp / "area.sav"
            save.write_bytes(archive.read(f"{ed}-{dex}.sav"))
            with play(core, rom, save, tmp) as run:
                x, y = check_area(run, dex, xy, out)
                state = core.read32(0x02009A74)
                for scale, cells in [(1, EAST), (2, ZOOM)]:
                    if scale == 2:
                        run.press(1, wait=60)
                    assert core.read8(state + 40) == scale - 1
                    left, top = core.read8(state + 42), core.read8(state + 43)
                    sprite = 0x02039D50 + 68 * core.read8(state + 6)
                    point = core.read16(sprite + 32), core.read16(sprite + 34)
                    assert point == (8 + (x - left) * scale, 24 + (y - top) * scale)
                    label = f"{dex}-{scale}x"
                    seen = set()
                    for _ in range(50):
                        frame = screen(core)
                        visible = frame.getpixel(point) == (255, 214, 33)
                        if visible not in seen:
                            seen.add(visible)
                            tag = "marca" if visible else "fundo"
                            frame.save(out / f"{label}-{tag}.png")
                            if not visible and dex != 492:
                                for u, v in cells:
                                    pixel = 8 + u - left * scale, 24 + v - top * scale
                                    assert frame.getpixel(pixel) == (24, 115, 0)
                        if len(seen) == 2:
                            break
                        core.frames(1, 0)
                    assert seen == {True, False}, label
                    results[label] = [x, y, left, top, *point]
    return results
