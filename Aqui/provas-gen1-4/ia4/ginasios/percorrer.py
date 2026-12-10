"""Retest the eight physical gyms by controller with their completed campaign save."""

import argparse
import ctypes
import hashlib
import json
from pathlib import Path
import struct
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tools/hoenn"))
sys.path.insert(0, str(ROOT / "Aqui/provas-gen1-4/ia4/estojo"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from batalha import finish_battle
from campo import cross, place_outside
from validar import ROMS, Run, capture
from extra_gym_interiors import GEOMETRY, plan

BASE = 0x08000000
GROUPS = 0x09516C90
UP, DOWN, LEFT, RIGHT = 64, 128, 32, 16


def warp_record(data, group, number, entry=0):
    def pointer(offset):
        return struct.unpack_from("<I", data, offset)[0] - BASE

    header = pointer(pointer(GROUPS - BASE + 4 * group) + 4 * number)
    events = pointer(header + 4)
    assert entry < data[events + 1]
    return struct.unpack_from("<hhBBBB", data, pointer(events + 8) + 8 * entry)


def prepare_rematch(r, index):
    # Change only the disposable setup, before entering this gym.
    save = r.c.read32(0x030052CC)
    for flag in [
        0x1000 + index,
        0x1040 + index,
        0x1048 + index,
        *range(0x1009 + 4 * index, 0x100D + 4 * index),
    ]:
        byte = save + 0x1E30 + flag // 8
        r.c.write8(byte, r.c.read8(byte) & ~(1 << (flag % 8)))
    opt = r.c.read32(0x030052D0) + 0x14
    r.c.write16(opt, (r.c.read16(opt) & ~7) | 2 | 0x200 | 0x400)


def trainer_position(run, trainer):
    local_id = 3 + (trainer - 1769) % 4
    for index in range(16):
        actor = 0x02001590 + 36 * index
        if run.c.read8(actor) & 1 and run.c.read8(actor + 8) == local_id:
            return run.c.read16(actor + 16) - 7, run.c.read16(actor + 18) - 7
    return None


def move_to(r, target, pending=None, observed=None):
    for step in range(300):
        x, y = r.position()
        if (x, y) == tuple(target):
            return step
        tx, ty = target
        assert x == tx or y == ty, ("Non-axial path", (x, y), target)
        direction = RIGHT if x < tx else LEFT if x > tx else DOWN if y < ty else UP
        visible_at = trainer_position(r, pending[0]) if pending else None
        # A direction change can initially only turn the avatar.
        for _ in range(6):
            r.c.frames(4, direction)
            if r.position() != (x, y):
                break
        r.c.frames(14, 0)
        if not r.unlocked() and pending:
            trainer = pending.pop(0)
            point = r.position()
            assert (
                visible_at is not None
                and abs(x - visible_at[0]) <= 7
                and abs(y - visible_at[1]) <= 4
            )
            distance = abs(point[0] - visible_at[0]) + abs(point[1] - visible_at[1])
            assert 1 <= distance <= 6 and (
                point[0] == visible_at[0] or point[1] == visible_at[1]
            )
            finish_battle(r, trainer)
            assert all(not r.flag(0x1000 + next_id - 1760) for next_id in pending)
            observed.append(
                dict(
                    trainer=trainer,
                    trigger=point,
                    player_before=(x, y),
                    trainer_before=visible_at,
                    distance=distance,
                )
            )
        assert r.position() != (x, y) and r.unlocked(), (
            "Blocked",
            r.location(),
            (x, y),
            target,
        )
    raise RuntimeError("Path did not terminate")


def change_map(r, key, expected):
    assert cross(r, expected, key), ("Door", r.location(), r.position(), expected)


def check_gym(r, data, index, key, output, tmp):
    prepare_rematch(r, index)
    room = plan(key)
    x, y, _, ext_door, ext_number, ext_group = warp_record(data, 87, index)
    entrance = warp_record(data, ext_group, ext_number, ext_door)
    assert entrance[4:] == (index, 87) and (x, y) == tuple(room["entry"])
    exterior = (ext_group, ext_number)
    # The laboratory has an east-facing stair. The other seven doors face south.
    approach = (
        (entrance[0] - 1, entrance[1])
        if key == "OAK"
        else (entrance[0], entrance[1] + 1)
    )
    place_outside(r, exterior, *approach, dialogue=key == "CANDICE")
    change_map(r, RIGHT if key == "OAK" else UP, (87, index))
    path = [tuple(p) for p in room["marked_route"]]
    start = r.position()
    # The engine deposits the player one tile inside the door.
    assert start[0] == x and y - 2 <= start[1] <= y
    turns = [start] + path[1:]
    forward = 0
    pending = list(range(1769 + 4 * index, 1773 + 4 * index))
    observed = []
    for i, point in enumerate(turns[1:], start=1):
        forward += move_to(r, point, pending, observed)
        if i == len(turns) // 2:
            saved_at = r.position()
            r.save_continue(tmp / (key + ".sav"))
            assert r.location() == (87, index) and r.position() == saved_at
    assert r.position() == tuple(room["leader_approach"])
    assert 1 in r.visible(), r.visible()
    # Refresh the player's facing and let tile scrolling finish.
    r.press(UP, hold=2, wait=60)
    assert r.position() == tuple(room["leader_approach"])
    capture(r.c).save(output / (key.lower() + ".png"))
    assert not pending and len(observed) == 4
    r.press(1, wait=70)
    finish_battle(r, 1760 + index)
    assert r.flag(0x1040 + index) and r.flag(0x1048 + index), ("Reward", key)
    back = 0
    for target in reversed(turns[1:-1]):
        back += move_to(r, target)
    back += move_to(r, (x, y - 1))
    change_map(r, DOWN, exterior)
    assert (
        abs(r.position()[0] - entrance[0]) <= 1
        and abs(r.position()[1] - entrance[1]) <= 2
    )
    return dict(
        leader=key,
        exterior=exterior,
        interior=[87, index],
        exterior_door=entrance[:2],
        walked_route=turns,
        steps_to_leader=forward,
        steps_back_before_door=back,
        save_continue_at=saved_at,
        returned_to=r.position(),
        students=observed,
        leader_trainer=1760 + index,
        badge_and_tm_received=True,
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=ROMS)
    p.add_argument("rom", type=Path)
    p.add_argument("bridge", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--gym", choices=GEOMETRY)
    a = p.parse_args()
    data = a.rom.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    assert sha == ROMS[a.edition]
    save = (
        ROOT
        / "Aqui/provas-ia2-gen1-4/24-insignias"
        / (a.edition.lower() + "-24-insignias.sav")
    )
    core = ctypes.CDLL(str(a.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    a.output.mkdir(parents=True, exist_ok=True)
    for i, key in enumerate(GEOMETRY):
        if a.gym and a.gym != key:
            continue
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            r = Run(core, a.rom.resolve(), save, tmp, 0x081A7A31)
            try:
                r.initial_party = bytes(core.read8(0x020365CC + i) for i in range(600))
                result = check_gym(r, data, i, key, a.output, tmp)
                result.update(edition=a.edition, rom_sha256=sha, battery=save.name)
                (a.output / (key.lower() + ".json")).write_text(
                    json.dumps(result, indent=2) + "\n"
                )
                print(a.edition, key, result["steps_to_leader"], flush=True)
            finally:
                core.stop()


if __name__ == "__main__":
    main()
