"""Test a reciprocal doorway on each allocated map in the two released ROMs."""

import argparse
from registro import write_records
import csv
import ctypes
import hashlib
from pathlib import Path
import struct
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "estojo"))
sys.path.insert(0, str(HERE.parent))
from campo import cross, field_ready, place_outside
from validar import ROMS, ROOT, Run

DIRS = [(0, -1, 64), (0, 1, 128), (-1, 0, 32), (1, 0, 16)]
BASE = 0x08000000


class Cart:
    def __init__(self, data):
        self.data = data

    def ptr(self, offset):
        return struct.unpack_from("<I", self.data, offset)[0] - BASE

    def room(self, room):
        g, n = room
        header = self.ptr(self.ptr(0x1516C90 + 4 * g) + 4 * n)
        events = self.ptr(header + 4)
        layout = self.ptr(header)
        w, h = struct.unpack_from("<II", self.data, layout)
        count = self.data[events + 1]
        warp_ptr = self.ptr(events + 8)
        warps = [
            struct.unpack_from("<hhBBBB", self.data, warp_ptr + 8 * i)
            for i in range(count)
        ]
        return w, h, self.ptr(layout + 12), warps

    def walkable(self, desc, x, y):
        w, h, tiles, _ = desc
        return (
            0 <= x < w
            and 0 <= y < h
            and struct.unpack_from("<H", self.data, tiles + 2 * (y * w + x))[0] & 0x0C00
            == 0
        )


def roundtrip(run, cart, key, src, rec, dst, back):
    dx, dy, button = key
    sx, sy = rec[:2]
    place_outside(run, src, sx - dx, sy - dy, dialogue=src == (0, 1))
    if not cross(run, dst, button):
        return None
    start = run.position()
    ex, ey = back[:2]
    if abs(start[0] - ex) + abs(start[1] - ey) > 2:
        return None

    def confirmed():
        if run.location() != src or not field_ready(run):
            return None
        x, y = run.position()
        if abs(x - sx) + abs(y - sy) <= 2:
            return {"arrival": start, "return": (x, y)}
        return None

    # At a directional stair the exit may be on the landing itself. Test
    # each approach from the same landing using only the controller.
    if start == (ex, ey):
        for ax, ay, b in DIRS:
            run.press(b, hold=11, wait=135)
            if run.location() != dst:
                return confirmed()
            if run.position() == start:
                continue
            if run.position() != (ex + ax, ey + ay):
                return None
            reverse = next(k for vx, vy, k in DIRS if (vx, vy) == (-ax, -ay))
            run.press(reverse, hold=11, wait=135)
            if run.location() != dst:
                return confirmed()
            if run.position() != start:
                return None
        return None

    x, y = start
    for ax, ay, b in DIRS:
        if (x + ax, y + ay) == (ex, ey) and cross(run, src, b):
            return confirmed()
    return None


def audit(run, cart, battery, row):
    dst = (int(row["group"]), int(row["number"]))
    desc = cart.room(dst)
    possible = []
    for idx, back in enumerate(desc[3]):
        ex, ey, _, dw, dn, dg = back
        if dg == 127 or dn == 127 or (dg, dn) == dst or dg >= 99:
            continue
        src = (dg, dn)
        exterior = cart.room(src)
        if dw >= len(exterior[3]):
            continue
        rec = exterior[3][dw]
        if rec[4:] != (dst[1], dst[0]) or rec[3] >= len(desc[3]):
            continue
        actual = desc[3][rec[3]]
        if actual[4:] != (dn, dg):
            continue
        for order, d in enumerate(DIRS):
            if cart.walkable(exterior, rec[0] - d[0], rec[1] - d[1]):
                possible.append((order, idx, src, rec, actual, d))
    result = dict(
        map_id=row["map_id"],
        indices=dst,
        dimensions=desc[:2],
        registered_exits=len(desc[3]),
    )
    failures = []
    for _, idx, src, rec, back, d in sorted(possible):
        try:
            if not run.unlocked():
                run.c.stop()
                run.boot(battery)
            observed = roundtrip(run, cart, d, src, rec, dst, back)
            if observed:
                result.update(
                    status="percurso",
                    exterior=src,
                    porta_externa=rec[:2],
                    porta_interna=back[:2],
                    **observed,
                )
                return result
        except (AssertionError, RuntimeError):
            pass
        failures.append([src, rec[:2], d[2]])
    result.update(
        status="sem_par_reciproco" if not possible else "pendente_de_percurso",
        tentativas=failures,
    )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", choices=ROMS)
    parser.add_argument("rom", type=Path)
    parser.add_argument("bridge", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    data = args.rom.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    assert sha == ROMS[args.edition]
    cart = Cart(data)
    battery = (
        ROOT
        / "Aqui/provas-ia2-gen1-4/24-insignias"
        / (args.edition.lower() + "-24-insignias.sav")
    )
    core = ctypes.CDLL(str(args.bridge.resolve()))
    rows = list(csv.DictReader((HERE / "indices.tsv").open(), delimiter="\t"))
    assert len({r["map_id"] for r in rows}) == len(rows) == 166
    out = []
    with tempfile.TemporaryDirectory() as td:
        r = Run(core, args.rom.resolve(), battery, Path(td), 0x081A7A31)
        try:
            for row in rows:
                out.append(audit(r, cart, battery, row))
                if len(out) % 10 == 0:
                    print(args.edition, len(out), out[-1]["status"], flush=True)
        finally:
            core.stop()
    write_records(args.output, args.edition, sha, "results", out)


if __name__ == "__main__":
    main()
