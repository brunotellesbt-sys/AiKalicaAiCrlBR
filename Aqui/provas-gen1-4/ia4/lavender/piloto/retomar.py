"""Reopen a campaign save with both identical ladders inside the saved map view."""

import json
from zipfile import ZipFile

from cavernas import CERULEAN, ROOT
from conferir import tower
from interiores_teste import check_grid, grid_differences
from testar import place, screen, transfer


def old_entrances(core, parent, rom, cart, ed, high, tmp, out, play):
    # Both ladders are visible from (5,7) but only (5,6) is retired.
    name = "CeruleanCave_1F_Frlg"
    assert cart.map_ids[cart.symbols[name]] == CERULEAN
    assert len(cart.warps(name)) == 8
    grid = cart.terrain(name)[2]
    assert grid[6 * 40 + 5] == 0x3281 and grid[7 * 40 + 1] == 0x3285
    result = {}
    old = tmp / "old.sav"
    with play(core, parent, high, tmp) as run:
        place(run, CERULEAN, (5, 7))
        screen(run.c).save(out / "cerulean-antes.png")
        result["old_sha256"] = run.save_continue(old)
        assert list(grid_differences(run, cart, name)) == [(5, 6, 0x3285)]
        transfer(run, 64, (98, 44))
        assert run.position() == (5, 4)
    with play(core, rom, old, tmp) as run:
        assert run.position() == (5, 7) and run.location() == CERULEAN
        result["restored_cells"] = check_grid(run, cart, name)
        screen(run.c).save(out / "cerulean-depois.png")
        run.walk("up", 1)
        run.c.frames(180, 0)
        assert (
            run.position() == (5, 6) and run.location() == CERULEAN and run.unlocked()
        )
        result["new_sha256"] = run.save_continue(tmp / "floor.sav")
        check_grid(run, cart, name)
        run.walk("down", 1)
        place(run, CERULEAN, (1, 6))
        transfer(run, 128, (35, 74))
        assert run.position() == (5, 7)
        run.walk("right", 1)
        transfer(run, 32, CERULEAN)
        assert run.position() == (1, 7)
        screen(run.c).save(out / "cerulean-volta.png")
        result["original_ladder"] = run.position()
        place(run, CERULEAN, (2, 5))
        transfer(run, 64, (35, 73))
        assert run.position() == (5, 6)
        result["second_floor"] = run.position()
    with ZipFile(ROOT / f"Aqui/ia6-kanto/interiores/{ed}.zip") as archive:
        old.write_bytes(archive.read("torre/recovery/antes/jogo.sav"))
        steps = json.loads(archive.read("torre/recovery/antigo/resultado.json"))[
            "controls"
        ]
    with play(core, rom, old, tmp) as run:
        result["tower"] = tower(run, steps, tmp, out)
    return result
