"""Start with a campaign battery, then walk the new layouts using controls."""

import argparse
import ctypes
import json
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(HERE.parent / "ginasios"), str(ROOT / "mods/hoenn/gen1-4-plantas")]
import itertools

from alcance import probe
from percorrer import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    capture,
    change_map,
    finish_battle,
    move_to,
    place_outside,
    prepare_rematch,
    trainer_position,
    warp_record,
)
from plantas import FACING, SPECS, layout
from revisao import Cart, Run, unlock


def run_route(game, rom, i, out):
    key, _w, _h, path, gates = SPECS[i]
    prepare_rematch(game, i)
    x, y, _, door, num, group = warp_record(rom, 87, i)
    ex, ey, _, _, room, bank = warp_record(rom, group, num, door)
    assert (bank, room) == (87, i) and (x, y) == path[0]
    outer = (group, num)
    start = (ex - 1, ey) if i == 7 else (ex, ey + 1)
    place_outside(game, outer, *start, dialogue=i == 4)
    capture(game.c).save(out / f"{i}-fora.png")
    change_map(game, RIGHT if i == 7 else UP, (87, i))
    assert game.position() in [(x, y), (x, y - 1)] and 2 in game.visible()
    turns = [game.position()] + path[1:]
    pending = list(range(1769 + 4 * i, 1773 + 4 * i))
    seen = []
    points = []
    count = 0
    saved = None
    capture(game.c).save(out / f"{i}-dentro.png")
    for a, b in itertools.pairwise(turns):
        u, v = a
        dx = (u < b[0]) - (u > b[0])
        dy = (v < b[1]) - (v > b[1])
        while (u, v) != b:
            target = u + dx, v + dy
            if len(seen) < 4 and target == gates[len(seen)][:2]:
                before = len(seen)
                assert trainer_position(game, pending[0]) == layout(i)[3][before][:2]
                capture(game.c).save(out / f"{i}-abordagem-{before}.png")
                count += move_to(game, target, pending, seen)
                assert len(seen) == before + 1 and seen[-1]["distance"] == 3
                print(key, "trainer", before + 1, flush=True)
                capture(game.c).save(out / f"{i}-venceu-{before}.png")
            else:
                count += move_to(game, target)
            u, v = target
            points.append(target)
            if len(seen) == 2 and saved is None and target != gates[1][:2]:
                saved = target
                save = out / f"{i}-meio.sav"
                game.save_continue(save)
                assert game.position() == saved and game.location() == (87, i)
                assert all(game.flag(0x1000 + s["trainer"] - 1760) for s in seen)
                assert not any(game.flag(0x1000 + s - 1760) for s in pending)
                capture(game.c).save(out / f"{i}-continue.png")
    assert not pending and saved and len(seen) == 4 and 1 in game.visible()
    game.press({7: UP, 8: DOWN, 9: LEFT, 10: RIGHT}[FACING.get(i, 7)], hold=2, wait=60)
    assert game.position() == path[-1]
    capture(game.c).save(out / f"{i}-lider.png")
    game.press(1, wait=70)
    finish_battle(game, 1760 + i)
    assert game.flag(0x1040 + i) and game.flag(0x1048 + i)
    back = 0
    for target in reversed(turns[1:-1]):
        back += move_to(game, target)
    back += move_to(game, (x, y - 1))
    assert back + turns[0][1] - (y - 1) == count
    change_map(game, DOWN, outer)
    returned = game.position()
    assert abs(returned[0] - ex) <= 1 and abs(returned[1] - ey) <= 2
    game.save_continue(out / f"{i}-volta.sav")
    assert game.location() == outer and game.position() == returned
    assert game.flag(0x1040 + i) and game.flag(0x1048 + i)
    capture(game.c).save(out / f"{i}-volta.png")
    return {
        "path": turns,
        "steps": count,
        "students": seen,
        "save": saved,
        "back": back,
        "exterior": outer,
        "door": (ex, ey),
        "returned": returned,
        "leader": 1760 + i,
        "reward_after_outside_continue": True,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=["Normal", "Hard"])
    for key in ["rom", "bridge", "output"]:
        p.add_argument(key, type=Path)
    p.add_argument("--only", nargs="+", type=int, default=[3, 1, 0, 2, 4, 5, 6, 7])
    p.add_argument("--use", type=Path)
    p.add_argument(
        "--mode", choices=["route", "sight", "both", "unlock"], default="both"
    )
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=True)
    core = ctypes.CDLL(str(a.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    a.save = (
        ROOT
        / f"Aqui/provas-ia2-gen1-4/24-insignias/{a.edition.lower()}-24-insignias.sav"
    )
    battery = a.use or unlock(a, core)[0]
    if a.mode == "unlock":
        return
    data = a.rom.read_bytes()
    cart = Cart(data)
    for i in a.only:
        key = SPECS[i][0]
        for mode in ("route", "sight"):
            if a.mode not in ("both", mode):
                continue
            print(a.edition, key, mode, flush=True)
            with TemporaryDirectory() as td:
                tmp = Path(td)
                game = Run(core, a.rom.resolve(), battery, tmp, 0x081A7A31)
                result = {
                    "edition": a.edition,
                    "room": (87, i),
                    "key": key,
                    "rom_sha256": sha256(data).hexdigest(),
                    "battery": sha256(battery.read_bytes()).hexdigest(),
                }
                try:
                    game.initial_party = bytes(
                        core.read8(0x020365CC + j) for j in range(600)
                    )
                    if mode == "route":
                        result.update(run_route(game, data, i, a.output))
                    else:
                        students = [
                            {
                                "position": (x, y),
                                "sight": 6,
                                "facing": {7: "UP", 8: "DOWN", 9: "LEFT", 10: "RIGHT"}[
                                    f
                                ],
                            }
                            for x, y, f in layout(i)[3]
                        ]
                        result["sight"] = probe(game, cart, i, key, students=students)
                    (a.output / f"{i}-{mode}.json").write_text(
                        json.dumps(result, indent=2) + "\n"
                    )
                except Exception:
                    capture(core).save(a.output / f"{i}-falha.png")
                    print("stop", game.position(), game.location(), flush=True)
                    raise
                finally:
                    core.stop()


if __name__ == "__main__":
    main()
