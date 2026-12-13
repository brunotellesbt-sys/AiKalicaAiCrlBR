"""Compare old saves with/without the list of rooms added to Continue."""

import json
import tempfile
from hashlib import sha256
from pathlib import Path

# isort: off
from salas import play, place, settings, screen
from vestibulos import BEACH, START, STUB, apply
from interiores_teste import grid_differences, check_grid
from teste import campaign_maps, at, rows
# isort: on


def main():
    a = settings()
    original = apply((BEACH / (a.ed + ".bps")).read_bytes(), a.old.read_bytes())
    data = a.rom.read_bytes()
    ctl = bytearray(data)
    ctl[STUB:START] = original[STUB:START]
    cases = [r for r in rows() if r["parent"] == "JourneySanctuaryTempestades"]
    cart = campaign_maps(data, cases)
    name = cases[0]["parent"]
    room = (83, 0)
    start = (13, 19)
    result = {"rom_sha256": sha256(data).hexdigest()}
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        save = tmp / "old.sav"
        old = tmp / "213.gba"
        control = tmp / "control.gba"
        old.write_bytes(original)
        control.write_bytes(ctl)
        with play(a.core, old, a.save, tmp) as run:
            place(run, room, start)
            result["old_save"] = run.save_continue(save)
        with play(a.core, control, save, tmp) as run:
            at(run, room, start)
            diff = list(grid_differences(run, cart, name))
            assert diff
            result["stale"] = len(diff)
            run.c.frames(170, 0)
            screen(run.c).save(a.out / "sem-ajuste.png")
        with play(a.core, a.rom, save, tmp) as run:
            at(run, room, start)
            result["checked"] = check_grid(run, cart, name)
            run.c.frames(170, 0)
            screen(run.c).save(a.out / "corrigido.png")
    print(a.ed, result)
    (a.out / "cache.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
