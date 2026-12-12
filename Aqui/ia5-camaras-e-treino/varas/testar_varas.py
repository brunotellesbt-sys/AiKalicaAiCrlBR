"""Exercise rod donors, native fishing and Continue on disposable Gen 1–4 batteries."""

import argparse
from contextlib import contextmanager
import ctypes
from dataclasses import dataclass
import json
from pathlib import Path
import struct
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-varas"
SEEDS = ROOT / "Aqui/provas-ia2-gen1-4"
sys.path.insert(0, str(HERE.parent / "bilhetes"))
from bilhetes import (
    ACTION,
    BATTLE,
    DEX,
    FIELD,
    Run,
    Services,
    apply,
    digest,
    face,
    fill,
    finish,
    fingerprint,
    place,
    restore,
    reverse,
    stock_ball,
    throw,
    transfer,
    walk,
)


@dataclass(frozen=True)
class Donor:
    name: str
    flag: int
    outside: tuple
    start: tuple
    inside: tuple | None
    path: str


PAIRS = {
    709: (
        Donor("Dewford", 0x101, (0, 11), (11, 13), None, "R"),
        Donor("Vermilion", 0x1170, (37, 5), (9, 7), (43, 0), "U"),
    ),
    710: (
        Donor("Route118", 0xE3, (0, 33), (29, 9), None, "L"),
        Donor("Fuchsia", 0x1173, (37, 7), (38, 32), (45, 8), "UURRR"),
    ),
    711: (
        Donor("Mossdeep", 0x98, (0, 6), (49, 7), (14, 6), "UUR"),
        Donor("Route12", 0x117B, (37, 30), (12, 87), (57, 2), "UUR"),
    ),
}


@contextmanager
def session(core, rom, seed, folder):
    run = Run(core, rom, seed, folder, FIELD)
    try:
        assert core.read8(core.read32(0x030052D0) + 30) & 7 == 2  # Text speed FAST
        yield run
    finally:
        core.stop()


def dewford(run):
    # This fisherman patrols the row. Wait for him to finish a step directly south.
    c = run.c
    assert run.position() == (12, 13) and 3 in run.visible()
    for _ in range(2400):
        for a in range(0x02001590, 0x02001590 + 16 * 36, 36):
            if (
                c.read8(a) & 1
                and c.read8(a + 8) == 3
                and c.read16(a + 16) == c.read16(a + 20) == 19
                and c.read16(a + 18) == 21
            ):
                # The actor can leave during a turn. Stay on this tile and wait for the next pass.
                if c.read8(0x02001590 + 24) & 15 != 1:
                    run.press(128, 1, 18)
                    assert run.position() == (12, 13)
                run.press(1, wait=80)
                if not run.unlocked():
                    return
        c.frames(1, 0)
    raise AssertionError("Pescador de Dewford")


def visit(run, donor, decline=False):
    place(run, donor.outside, donor.start)
    if donor.inside:
        transfer(run, 64, donor.inside)
    walk(run, donor.path)
    if donor.name == "Dewford":
        dewford(run)
    else:
        face(run, 64)
    finish(run, 2 if decline else 1)
    walk(run, reverse(donor.path))
    if donor.inside:
        transfer(run, 128, donor.outside)
    assert (run.location(), run.position()) == (donor.outside, donor.start)


def inventory(run, item):
    svc = Services(run)
    return (svc.native(0x08168450, item), svc.native(0x081680E4, item, 1))


def receipts(run, item):
    return [d.name for d in PAIRS[item] if run.flag(d.flag)]


def crossing(run, item, order, original):
    first, other = PAIRS[item][::order]
    assert not receipts(run, item) and inventory(run, item) == (0, 0)
    if not original:

        def key():
            return run.c.read16(run.c.read32(0x030052D0) + 0xB4)

        before = key()
        backup = fill(run, item)
        visit(run, first)
        assert not receipts(run, item) and inventory(run, item) == (0, 0), first
        # Map changes can rotate the quantity key while the pocket is full.
        delta = before ^ key()
        restore(
            run, b"".join(struct.pack("<HH", n, q ^ delta) for n, q in struct.iter_unpack("<HH", backup))
        )
        assert all(inventory(run, old) == (1, 0) for old in PAIRS if old < item)
        visit(run, first, decline=True)
        assert not receipts(run, item) and inventory(run, item) == (0, 0), first
    visit(run, first)
    assert inventory(run, item) == (1, 0) and receipts(run, item) == [first.name]
    report = dict(primeiro=first.name, segundo=other.name)
    if not original:
        report["save"] = Services(run).save_and_continue(run.folder / f"{first.name}.sav")
        assert all(inventory(run, rod) == (int(rod <= item), 0) for rod in PAIRS)
        assert receipts(run, item) == [first.name]
    visit(run, other)
    duplicate = original and item != 710
    expected = [d.name for d in PAIRS[item]] if duplicate else [first.name]
    report["quantidade"] = inventory(run, item)[0]
    report["recibos"] = receipts(run, item)
    assert report["quantidade"] == 1 + duplicate and report["recibos"] == expected, report
    visit(run, first)
    assert inventory(run, item) == (1 + duplicate, 0) and receipts(run, item) == expected
    return report


def legacy(run, mode):
    for item, pair in PAIRS.items():
        svc = Services(run)
        if mode == "recibo":
            if item == 710:
                continue
            # One old receipt without a rod. The other donor remains available.
            assert inventory(run, item) == (0, 0)
            svc.native(0x0811E630, pair[0].flag)
            visit(run, pair[1])
            assert inventory(run, item) == (1, 0) and len(receipts(run, item)) == 2
            continue
        qty = 2 if mode == "duplicada" else 1
        if mode == "pc":
            assert svc.native(0x08168124, item, 1)
            expected = (0, 1)
        else:
            for _ in range(qty):
                assert svc.native(0x0816869C, item, 1)
            expected = (qty, 0)
        for donor in pair:
            assert inventory(run, item) == expected and not receipts(run, item)
            visit(run, donor)
            assert inventory(run, item) == expected and not receipts(run, item), (mode, donor)


def cast(run, item):
    c = run.c
    # Prepare only the SELECT binding. The rod came from the dialogue.
    assert inventory(run, item) == (1, 0)
    c.write16(c.read32(0x030052CC) + 0x496, item)
    for attempt in range(1, 241):
        run.press(4, wait=10)
        hooked = False
        for frame in range(1200):
            if c.read32(0x030067D8) == BATTLE:
                assert hooked
                for _ in range(70):
                    if fingerprint(run, (154, 126, 233, 151)) == ACTION:
                        return attempt, c.read16(0x02000460)
                    run.press(1, wait=45)
                raise AssertionError("Menu de batalha")
            task = next(
                (
                    a
                    for a in range(0x03006D3C, 0x03006D3C + 640, 40)
                    if c.read8(a + 4) and c.read32(a) == 0x08152A09
                ),
                None,
            )
            state = c.read16(task + 8) if task else -1
            hooked |= state in (11, 12)
            if not hooked and not task and frame > 10 and run.unlocked():
                c.frames(18 + attempt % 31, 0)
                break
            # Wait for the bite before pressing A. Dismiss the failure message if necessary.
            c.frames(2, int(state in (8, 9, 11, 12, 13, 14, 15, 16, 17) and frame % 4 == 0))
        else:
            raise AssertionError(("Pesca", item, run.location(), run.position(), state))
    raise AssertionError(("Sem fisgada", item))


def fishing(run, item, area):
    svc = Services(run)
    phase = svc.native(0x081799CC)
    assert phase == (0 if item == 709 else 2)
    if item == 709:
        assert (run.location(), run.position()) == ((3, 1), (7, 4))
        walk(run, "DDDD")
        transfer(run, 128, (0, 11))
        walk(run, "R" * 10 + "DD")
        dewford(run)
        finish(run)
        walk(run, "RRUU")
        run.press(64, wait=20)
        donor = PAIRS[item][0]
    elif item == 710:
        donor = PAIRS[item][0]
        visit(run, donor)
        walk(run, "L")
        run.press(32, wait=20)
    else:
        donor = PAIRS[item][1]
        visit(run, donor)
        walk(run, "LLLUUU")
        run.press(64, wait=20)
    assert receipts(run, item) == [donor.name]
    pos = run.position()
    assert pos == {709: (14, 11), 710: (28, 9), 711: (9, 84)}[item]
    stock_ball(run)
    attempt, dex = cast(run, item)
    assert 1 <= dex <= 493
    group, number = donor.outside
    points = [
        (x, y)
        for n, mid, x, y, _, cap in struct.iter_unpack("<HHBBBB", area)
        if n == dex and mid == (group << 8 | number) and cap in (0, 4)
    ]
    assert points, (dex, donor.name)
    throw(run)
    run.c.frames(120, 0)
    assert run.unlocked(), (run.location(), run.position(), hex(run.c.read32(0x030067D8)))
    assert svc.native(DEX, dex, 1)
    save = svc.save_and_continue(run.folder / f"pesca-{item}.sav")
    assert run.location() == donor.outside and run.position() == pos
    assert (
        svc.native(DEX, dex, 1) and inventory(run, item) == (1, 0) and receipts(run, item) == [donor.name]
    )
    return dict(
        vara=item,
        origem=donor.name,
        fase=phase,
        margem=pos,
        lancamentos=attempt,
        chances_base_25_50_75=[svc.native(0x08179CBC, n) for n in (25, 50, 75)],
        especie=dex,
        area=points,
        save=save,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("core", type=Path)
    parser.add_argument("edition", choices=["Normal", "Hard"])
    parser.add_argument("source", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--v12", action="store_true", help="Usar os BPS sobre o Surf do #205")
    args = parser.parse_args()
    pack = PACK.parent / "gen1-4-varas-sevii" if args.v12 else PACK
    core = ctypes.CDLL(str(args.core.resolve()))
    core.image.restype = ctypes.c_void_p
    ed = args.edition
    seed = SEEDS / f"24-insignias/{ed.lower()}-24-insignias.sav"
    early = SEEDS / "luffy-rota13/Dewford-equipe-curada.sav"
    directory = args.out / ed
    directory.mkdir(parents=True, exist_ok=True)
    patch = pack / f"{ed}.bps"
    hashes = json.loads((pack / "manifest.json").read_text())[ed]
    assert hashes["parent_sha256"] == digest(args.source) and hashes["bps_sha256"] == digest(patch)
    report = dict(edicao=ed, **hashes, semente=digest(seed), dewford=digest(early))
    with tempfile.TemporaryDirectory() as td:
        rom = Path(td) / f"{ed}.gba"
        target = apply(patch.read_bytes(), args.source.read_bytes())
        rom.write_bytes(target)
        assert hashes["rom_sha256"] == digest(rom)
        for label, path in (("antes", args.source), ("depois", rom)):
            report[label] = []
            for order in (1, -1):
                with session(core, path, seed, directory) as run:
                    for item in PAIRS:
                        print(ed, label, order, item, flush=True)
                        report[label].append(crossing(run, item, order, label == "antes"))
        report["legado"] = []
        for mode in ("pc", "bolsa", "duplicada", "recibo"):
            with session(core, rom, seed, directory) as run:
                print(ed, mode, flush=True)
                legacy(run, mode)
                report["legado"].append(mode)
        report["pesca"] = []
        for item in PAIRS:
            with session(core, rom, early if item == 709 else seed, directory) as run:
                print(ed, "pesca", item, flush=True)
                report["pesca"].append(fishing(run, item, target[0x90495C:0x9098B4]))
    (args.out / f"{ed}.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
