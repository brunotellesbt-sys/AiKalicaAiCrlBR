"""Reproduce stale saved views on #183 and validate the fixed campaign."""

import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import tempfile

from interiores_teste import (
    HALL,
    campaign_maps,
    check_grid,
    grid_differences,
    interiores,
)
from testar import (
    FIELD,
    FLAGS,
    ROOT,
    Run,
    ChamberMaps,
    catch,
    go_out,
    place,
    rows,
    screen,
)


def exercise(core, args, cart, old_cart, case, tmp, battery):
    name = case["room"]
    room = cart.map_ids[cart.symbols[name]]
    dex = case.get("national_dex")
    save = tmp / "old.sav"
    run = Run(core, args.public.resolve(), battery, tmp, FIELD)
    try:
        if dex:
            x, y = case["position"]
            place(run, room, (x, y + 1))
            catch(run, case, tmp, FLAGS[dex])
        else:
            place(run, room, (10, 10))
        point = run.position()
        old_hash = run.save_continue(save)
    finally:
        core.stop()

    run = Run(core, args.parent.resolve(), save, tmp, FIELD)
    try:
        assert run.location() == room and run.position() == point
        before = len(list(grid_differences(run, old_cart, name)))
        screen(core).save(args.out / f"{name}-183.png")
    finally:
        core.stop()

    run = Run(core, args.rom.resolve(), save, tmp, FIELD)
    try:
        assert run.location() == room and run.position() == point
        count = check_grid(run, cart, name)
        screen(core).save(args.out / f"{name}-atual.png")
        run.save_continue(tmp / "again.sav")
        check_grid(run, cart, name)
        if dex:
            assert run.flag(FLAGS[dex]) and 1 not in run.visible()
        returned = go_out(run, cart, case)
        return dict(
            room=name,
            old_save_sha256=old_hash,
            position=point,
            different_tiles_before=before,
            checked_tiles_per_continue=count,
            different_tiles_after=0,
            returned=returned,
            target=run.location(),
        )
    finally:
        core.stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", choices=["Normal", "Hard"])
    for name in ("public", "parent", "rom", "bridge", "out"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    public = sha256(args.public.read_bytes()).hexdigest()
    expected = json.loads(
        (
            Path(__file__).parent / "antes-de-lavender" / (args.edition + ".json")
        ).read_text()
    )
    assert public == expected["rom_sha256"]
    data = args.rom.read_bytes()
    parent = args.parent.read_bytes()
    assert interiores.build(parent, args.edition) == data
    chambers = {
        r["national_dex"]: r for r in rows() if r["national_dex"] in (385, 485, 488)
    }
    cart = campaign_maps(data, chambers.values())
    old_cart = ChamberMaps(parent, chambers.values())
    cases = [HALL]
    for dex, other in ((385, 485), (485, 385)):
        link = chambers[other]
        cases.append(
            dict(chambers[dex], parent=link["parent"], entrance=link["entrance"])
        )
    battery = (
        ROOT
        / "Aqui/provas-ia2-gen1-4/24-insignias"
        / (args.edition.lower() + "-24-insignias.sav")
    )
    core = ctypes.CDLL(str(args.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    args.out.mkdir(parents=True, exist_ok=True)
    results = []
    with tempfile.TemporaryDirectory() as folder:
        for case in cases:
            row = exercise(core, args, cart, old_cart, case, Path(folder), battery)
            print(args.edition, row, flush=True)
            results.append(row)
    report = dict(
        edition=args.edition,
        public_sha256=public,
        parent_sha256=sha256(parent).hexdigest(),
        rom_sha256=sha256(data).hexdigest(),
        cases=results,
    )
    (args.out / "cache.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
