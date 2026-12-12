"""Keep Deoxys on Birth Island in the two Gen 1–4 campaign v11 builds."""

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [
    str(ROOT / "tools/hoenn"),
    str(HERE.parent / "gen1-4-fiery-victory"),
]
from build import AREA, entrance, header, ptr, put_ptr
from build_gen1_4_good_rod import RESULT, EventScripts, address, apply, bps, half, sha

PARENTS = {
    "Normal": "23529bf3deba96c9da1dc1ab6fa661c519ef559836385fa8b7786f8a44d2afd3",
    "Hard": "68e4007bccc5d06e83fde5de9678879ae54e6b2818727bc3c427857bc3def314",
}
START, LIMIT = 0x4E9900, 0x4E9F80
ISLANDS = {
    # Original transition, original triangle, caught flag
    (26, 58): (0x322547, 0x3225A1, 0x1AD),
    (36, 56): (0x33CE1A, 0x33CE74, 0x1A5A),
}
RUSTURF = (24, 4)
CHAMBER = (98, 32)
SCIENTIST = 0x2DCFE2
AURORA, PERMISSION = 730, 0xBCB


def scripts(parent):
    s = EventScripts(START)
    s.label("status")
    # Older builds can have any of these flags. Also consult the owned bit
    # and the campaign's existing badge requirements via JourneySpecialStatus.
    for flag in (0x1AD9, 0x1AD, 0x1A5A):
        s.raw(b"\x2b" + half(flag))
        s.jump("06 01", "caught")
    s.raw("16 04 80 82 01 23 d9 8e 17 08 03")
    s.label("caught")
    s.raw(b"\x16" + half(RESULT, 2) + b"\x03")

    for room, (transition, triangle, caught) in ISLANDS.items():
        s.label(("transition", room))
        if room == (36, 56):
            # The shared native puzzle checks Hoenn's counters on both maps.
            s.raw("16 34 40 00 00 16 35 40 00 00")
        s.jump("04", "status")
        s.eq(RESULT, 2, ("hide", room))
        s.jump("05", transition)
        s.label(("hide", room))
        s.raw(b"\x29" + half(caught))
        s.jump("05", transition)
        # Continue on an old island save can skip the transition script.
        s.label(("triangle", room))
        s.raw("6a 5a")
        s.jump("04", "status")
        s.eq(RESULT, 0, "locked")
        s.eq(RESULT, 2, 0x3E9955)
        s.jump("05", triangle + 2)  # original special, waitstate and battle
    s.label("locked")
    s.message("badges")
    s.raw("6c 02")

    s.label("scientist")
    s.eq(0x405D, 2, SCIENTIST)  # Keep the original Team Magma scene.
    s.raw(b"\x21" + half(0x40FE, 7))
    s.jump("06 00", SCIENTIST)  # Galactic not complete
    s.raw("6a 5a")
    s.jump("04", "status")
    s.eq(RESULT, 0, "locked")
    for check in (0x47, 0x4A):  # Bag or PC, including tickets without authorization
        s.raw(bytes([check]) + half(AURORA, 1))
        s.eq(RESULT, 1, "authorize")
    s.jump("0f 00", "signal")
    s.raw("09 05 68")  # yes/no
    s.eq(RESULT, 0, "end")
    s.raw("2f 15 00 30 28 1e 00 2f 15 00 30")  # pulse, pause, response
    s.message("reply")
    s.raw(b"\x1a" + half(0x8000, AURORA) + b"\x1a" + half(0x8001, 1) + b"\x09\x00")
    s.eq(RESULT, 0, "full")
    s.label("authorize")
    s.raw(b"\x29" + half(PERMISSION))
    s.message("port")
    s.label("end")
    s.raw("6c 02")
    s.label("full")
    s.message("retry")
    s.jump("05", "end")

    s.label("chamber")
    s.jump("03", 0x3E9942)  # original transition
    s.jump("05", "remove_stale")
    s.raw("00")
    s.label("remove_stale")
    s.raw("2b d9 1a")
    s.jump("06 01", "removed")
    s.raw("53 01 00 2a d9 1a")  # drop the saved sprite without claiming a capture
    s.label("removed")
    s.raw("02")
    s.label("old_actor")
    s.raw("6a 5a")
    s.message("moved")
    s.jump("05", "end")
    # Keep the original transition and frame events. Replace only the cached
    # ladder tile on Continue, leaving the rest of the saved view intact.
    s.label("rusturf")
    table = ptr(parent, header(parent, *RUSTURF) + 8)
    assert parent[table : table + 11] == bytes.fromhex(
        "03 95 71 2e 08 02 83 71 2e 08 00"
    )
    s.raw(parent[table : table + 10])
    s.jump("05", "floor")
    s.raw("00")
    s.label("floor")
    s.raw(b"\xa2" + half(31, 15, 0x201, 0) + b"\x02")
    s.text("badges", "First earn all the Badges\nin Hoenn and Kanto.")
    s.text("signal", "A pulse from Birth Island!\nSend a signal back?")
    s.text("reply", "The same pulse came back!\nTake this to investigate.")
    s.text("port", "Take the S.S. Ticket too.\nBoard at Lilycove Harbor.")
    s.text("retry", "Your Bag is full. Make room\nand come back for the ticket.")
    s.text("moved", "The signal moved to the sea.\nVisit Mossdeep Space Center.")
    return s.resolve(), s.labels


def actor(rom, room, index):
    events = ptr(rom, header(rom, *room) + 4)
    assert index < rom[events]
    return ptr(rom, events + 4) + 24 * index


def with_eon_ticket(edition, source):
    """Preserve #189 while keeping the public #188 cartridges as BPS inputs."""
    folder = HERE.parent / "gen1-4-eon-ticket"
    meta = json.loads((folder / "validation.json").read_text())[edition]
    patch = (folder / f"{edition}.bps").read_bytes()
    if sha(source) != meta["parent_sha256"] or sha(patch) != meta["patch_sha256"]:
        raise ValueError("Eon Ticket input does not match #189")
    result = apply(patch, source)
    if sha(result) != meta["rom_sha256"]:
        raise ValueError("Eon Ticket output does not match #189")
    return result


def build(edition, source):
    if sha(source) != PARENTS[edition]:
        raise ValueError(f"Expected Gen 1–4 {edition} from #188")
    parent = with_eon_ticket(edition, source)
    data, labels = scripts(parent)
    if START + len(data) > LIMIT or any(parent[START:LIMIT]):
        raise ValueError("Script allocation unavailable")
    rom = bytearray(parent)
    rom[START : START + len(data)] = data
    for room, (transition, triangle, _) in ISLANDS.items():
        table = ptr(rom, header(rom, *room) + 8)
        obj = actor(rom, room, 0)
        assert rom[table] == 3 and ptr(rom, table + 1) == transition
        assert (
            ptr(rom, obj + 16) == triangle
            and rom[triangle : triangle + 2] == b"\x6a\x5a"
        )
        put_ptr(rom, table + 1, labels["transition", room])
        put_ptr(rom, obj + 16, labels["triangle", room])
    donor = actor(rom, (14, 9), 1)
    assert ptr(rom, donor + 16) == SCIENTIST
    put_ptr(rom, donor + 16, labels["scientist"])

    # Warp 3 remains a landing point for batteries saved inside the old room.
    landing = entrance(rom, *RUSTURF, 3)
    assert rom[landing : landing + 8] == half(31, 15) + bytes([3, 0, 32, 98])
    rom[landing + 5 : landing + 8] = bytes([3, 4, 24])
    h = header(rom, *RUSTURF)
    layout = ptr(rom, h)
    block = ptr(rom, layout + 12) + 2 * (15 * 36 + 31)
    assert rom[block : block + 2] == half(0x3227)
    rom[block : block + 2] = half(0x3201)
    put_ptr(rom, h + 8, labels["rusturf"])
    old = actor(rom, CHAMBER, 0)
    events = ptr(rom, header(rom, *CHAMBER) + 4)
    assert rom[events] == 1 and ptr(rom, old + 16) == 0x3E9D9D
    rom[events] = 0
    put_ptr(rom, header(rom, *CHAMBER) + 8, labels["chamber"])
    rom[0x3E9D9D:0x3E9DA2] = b"\x05" + address(labels["old_actor"])
    # Use the existing Birth Island atlas point, shared with its wild encounters.
    marker = 0x905244
    assert AREA.unpack_from(rom, marker) == (386, 0x6220, 33, 84, 1, 0)
    AREA.pack_into(rom, marker, 386, 0x2438, 198, 107, 1, 0)
    return bytes(rom)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parents", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve() == args.parents.resolve():
        parser.error("Choose a separate output directory")
    args.output.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for edition, digest in PARENTS.items():
        name = f"Pokemon-Journey-Gen1-4-{edition}"
        parent = (args.parents / (name + ".gba")).read_bytes()
        target = build(edition, parent)
        patch = bps(parent, target)
        assert apply(patch, parent) == target
        (args.output / (name + ".gba")).write_bytes(target)
        (args.output / (name + ".bps")).write_bytes(patch)
        manifest[edition] = {"parent": digest, "target": sha(target), "bps": sha(patch)}
    (args.output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
