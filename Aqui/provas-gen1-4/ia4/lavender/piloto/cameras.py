"""Compare native views of the same sea tiles through the reciprocal seam."""

import ctypes
import json
import sys
import tempfile
from hashlib import sha256
from pathlib import Path

from teste import (
    BEACH,
    ROOT,
    SEA,
    at,
    candidate,
    paddle,
    patch,
    place,
    play,
    screen,
)


def observe(run, data, shift, out, name):
    core = run.c
    core.frames(210, 0)
    header = patch.header(data, *run.location())
    layout = patch.ptr(data, header)
    assert core.read32(0x02001AA0) == patch.BASE + layout
    width = core.read32(0x03002610)
    grid = core.read32(0x03002618)
    assert width == (68 if shift else 23)
    x, y = run.position()
    # Include the diagonal strips beyond the map rectangles and undefined
    # border cells. Relative coordinates are anchored on Sea000 (3,0).
    blocks = [
        core.read16(grid + 2 * ((y + dy + shift + 7) * width + x + dx + 7))
        for dy in range(-4, 4)
        for dx in range(-7, 8)
    ]

    # Avoid the swimmer and player sprites for the pixel comparison.
    def memory(start, count):
        return bytes(core.read8(start + i) for i in range(count))

    phases = {}
    for _ in range(64):
        sea = memory(0x06000000 + 32 * 0x1C6, 64)
        phase = sha256(sea).hexdigest()
        if phase not in phases:
            gfx = b"".join(
                memory(0x06000000 + 32 * i, 32)
                for i in (0x24E, 0x24F, 0x25E, 0x25F, 0x2EC, 0x2ED, 0x2FC, 0x2FD)
            )
            pal = b"".join(memory(0x05000000 + 32 * i, 32) for i in [0, 4, 9])
            image = screen(core)
            top = 8 + 16 * shift
            pixels = b"".join(
                image.crop((a, top, b, top + 128)).tobytes()
                for a, b in [(0, 80), (144, 240)]
            )
            if not phases:
                image.save(out / (name + ".png"))
            phases[phase] = sha256(gfx + pal + pixels).hexdigest()
        core.frames(2, 0)
    return blocks, phases


def inspect(run, data, out, beach=BEACH):
    place(run, SEA, (3, 0))
    at(run, SEA, (3, 0), True)
    seen = []
    for direction, shift, label in [
        (None, 0, "sul"),
        ("up", 1, "norte"),
        ("down", 0, "retorno"),
    ]:
        if direction:
            paddle(run, direction, 1)
        if shift:
            at(run, beach, (10, 55), True)
        else:
            at(run, SEA, (3, 0), True)
        seen.append(observe(run, data, shift, out, "camera-" + label))
    assert seen[0][0] == seen[1][0] == seen[2][0]
    phases = set.intersection(*(set(v) for _, v in seen))
    assert len(phases) == 8, [len(v) for _, v in seen]
    for phase in phases:
        assert len({v[phase] for _, v in seen}) == 1, phase
    return {"positions": len(seen[0][0]), "phases": seen[0][1]}


def main():
    ed, source, bridge, output = sys.argv[1:]
    data = candidate(Path(source).read_bytes(), ed)
    out = Path(output) / ed
    report = json.loads((out / "resultado.json").read_text())
    digest = sha256(data).hexdigest()
    assert digest == report["private_sha256"]
    core = ctypes.CDLL(str(Path(bridge).resolve()))
    core.image.restype = ctypes.c_void_p
    high = (
        ROOT
        / "Aqui/provas-ia2-gen1-4/24-insignias"
        / (ed.lower() + "-24-insignias.sav")
    )
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        rom = tmp / (ed + ".gba")
        rom.write_bytes(data)
        with play(core, rom, high, tmp) as run:
            proof = inspect(run, data, out)
        with play(core, rom, high, tmp) as run:
            from praia_teste import panorama

            panorama(run, out, full=True)
    proof["rom_sha256"] = digest
    (out / "cameras.json").write_text(json.dumps(proof, indent=2) + "\n")
    print(ed, len(proof["phases"]), "animation phases")


if __name__ == "__main__":
    main()
