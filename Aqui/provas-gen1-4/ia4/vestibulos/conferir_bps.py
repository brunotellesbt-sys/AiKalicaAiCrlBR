"""Check the standalone BPS and optional compatibility with #212 and #214."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

# isort: off
from salas import compare
from vestibulos import (
    BEACH,
    HERE,
    HALLS,
    STUB,
    LIMIT,
    apply,
    blocks,
    pointer,
    transform,
)
# isort: on


def read(path):
    return json.loads(path.read_text())


def digest(data):
    return sha256(data).hexdigest()


def check(base, ed):
    meta = read(HERE / "manifest.json")[ed]
    patch = (HERE / (ed + ".bps")).read_bytes()
    assert digest(base) == meta["parent_sha256"] and digest(patch) == meta["bps_sha256"]
    beach = apply((BEACH / (ed + ".bps")).read_bytes(), base)
    assert digest(beach) == meta["beach_sha256"]
    final = apply(patch, base)
    assert digest(final) == meta["rom_sha256"] and final == transform(beach)
    restored = bytearray(final)
    # The part of the stub before offset 80 includes the full list of islands.
    assert final[STUB : STUB + 80] == beach[STUB : STUB + 80]
    restored[STUB:LIMIT] = beach[STUB:LIMIT]
    for n in HALLS:
        compare(beach, final, n)
        layout, _, _ = blocks(beach, n)
        off = pointer(beach, layout + 12)
        for start, length in [(off, 968), (layout + 8, 4), (layout + 20, 4)]:
            restored[start : start + length] = beach[start : start + length]
    assert restored == beach
    return beach, final


def merge(onto, base, delta):
    combined = bytearray(onto)
    assert len(onto) == len(base) == len(delta)
    count = 0
    for i in range(0, len(base), 4096):
        old = base[i : i + 4096]
        new = delta[i : i + 4096]
        if old == new:
            continue
        for j, v in enumerate(new):
            if v != old[j]:
                assert combined[i + j] == old[j]
                combined[i + j] = v
                count += 1
    return bytes(combined), count


def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("--pallet", type=Path)
    a = p.parse_args()
    for ed in ("Normal", "Hard"):
        base = (a.base / (ed + ".gba")).read_bytes()
        beach, final = check(base, ed)
        print(ed, digest(final))
        if a.pallet:
            tutor = apply(
                (HERE.parent / "gen1-4-reaprendizado" / (ed + ".bps")).read_bytes(),
                base,
            )
            pallet = apply((a.pallet / (ed + ".bps")).read_bytes(), base)
            original = read(a.pallet / "joint.json")[ed]
            joined, n = merge(beach, base, tutor)
            joined, m = merge(joined, base, pallet)
            assert digest(joined) == original["target"]
            result = transform(joined)
            check1, _ = merge(final, base, tutor)
            check2, _ = merge(check1, base, pallet)
            assert result == check2
            print(ed, n, m, digest(result))


if __name__ == "__main__":
    main()
