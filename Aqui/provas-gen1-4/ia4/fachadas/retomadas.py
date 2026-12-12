"""Test old and fresh batteries on the sand beside each changed formation."""

import json
import tempfile
from pathlib import Path

from circuito import loaded, walk
from fachadas import FACES, HOOK, STUB
from teste import at
from vistas import caves, place, play, screen, settings, terrain


def stale_control(a, tmp, save, room, post):
    # Disable just the new resume hook in a temporary copy. Observe a stale
    # rock on the former summit before accepting the fixed build.
    control = bytearray(post)
    before = a.old.read_bytes()
    for offset, n in ((HOOK, 4), (STUB, 128)):
        control[offset : offset + n] = before[offset : offset + n]
    rom = tmp / "control.gba"
    rom.write_bytes(control)
    with play(a.core, rom, save, tmp):
        _, _, grid, _, door = terrain(post, room)
        x, y = door[:2]
        y -= 8
        stride = a.core.read32(0x03002610)
        block = a.core.read16(
            a.core.read32(0x03002618) + 2 * ((y + 7) * stride + x + 7)
        )
        assert block == 0x499 and block != grid[x, y], hex(block)
        screen(a.core).save(a.out / "cache-antigo.png")
        return block


def main():
    a = settings()
    post = a.rom.read_bytes()
    before = a.old.read_bytes()
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        for n, room in sorted(caves().items()):
            if a.only and n not in a.only:
                continue
            _, _, grid, _, door = terrain(post, room)
            x, y = door[:2]
            if n in FACES:
                start, end = (x + 6, y - 3), (x + 5, y - 1)
                route = [("down", 2), ("left", 1)]
            else:
                start, end = (x + 4, y - 7), (x, y - 8)
                route = [("left", 4), ("up", 1)]
            save = tmp / "old.sav"
            with play(a.core, a.old, a.save, tmp) as run:
                place(run, room, start)
                at(run, room, start)
                old = run.save_continue(save)
                loaded(run, before, room)
                screen(run.c).save(a.out / f"{n:02}-antes-continue.png")
            stale = stale_control(a, tmp, save, room, post) if n == 13 else None
            with play(a.core, a.rom, save, tmp) as run:
                at(run, room, start)
                tiles = loaded(run, post, room)
                screen(run.c).save(a.out / f"{n:02}-continue.png")
                for side, count in route:
                    walk(run, room, grid, side, count)
                at(run, room, end)
                fresh = run.save_continue(tmp / "new.sav")
                at(run, room, end)
                assert loaded(run, post, room) == tiles
                screen(run.c).save(a.out / f"{n:02}-nova.png")
                opposite = {"left": "right", "up": "down", "down": "up"}
                for side, count in reversed(route):
                    walk(run, room, grid, opposite[side], count)
                at(run, room, start)
            case = {
                "map": room,
                "old_sha256": old,
                "old_position": start,
                "after_sha256": fresh,
                "new_position": end,
                "checked_tiles_per_boot": tiles,
                "unpatched_cache": stale,
            }
            (a.out / f"{n:02}-save.json").write_text(json.dumps(case, indent=2) + "\n")
            print(n, room, "ready", flush=True)


if __name__ == "__main__":
    main()
