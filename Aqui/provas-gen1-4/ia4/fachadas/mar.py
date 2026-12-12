"""Reopen #210 batteries in Surf behind each island and disembark north."""

import json
import tempfile
from pathlib import Path

# isort: off
from circuito import loaded
from fachadas import FACES
from teste import at, mount, paddle
from vistas import caves, place, play, screen, settings, terrain
# isort: on


def main():
    a = settings()
    before = a.old.read_bytes()
    after = a.rom.read_bytes()
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        for n, room in sorted(caves().items()):
            if a.only and n not in a.only:
                continue
            _, _, grid, _, door = terrain(after, room)
            x, y = door[:2]
            y -= 13 if n in FACES else 9
            if n == 11:  # Two rows of reef north of the central tip.
                x += 3
                y += 1
            assert grid[x, y] == 0x112B and grid[x, y + 1] >> 12 == 3
            save = tmp / "sea.sav"
            with play(a.core, a.old, a.save, tmp) as run:
                place(run, room, (x, y))
                at(run, room, (x, y), True)
                old = run.save_continue(save)
                at(run, room, (x, y), True)
                loaded(run, before, room)
            with play(a.core, a.rom, save, tmp) as run:
                at(run, room, (x, y), True)
                count = loaded(run, after, room)
                screen(a.core).save(a.out / f"{n:02}-mar.png")
                paddle(run, "down", 1)
                run.c.frames(100, 0)
                at(run, room, (x, y + 1))
                screen(a.core).save(a.out / f"{n:02}-desembarque.png")
                mount(run, "up")
                at(run, room, (x, y), True)
            report = {
                "map": room,
                "surf": (x, y),
                "old_sha256": old,
                "checked_tiles": count,
            }
            (a.out / f"{n:02}-mar.json").write_text(json.dumps(report, indent=2) + "\n")
            print(a.ed, n, "surf", x, y, flush=True)


if __name__ == "__main__":
    main()
