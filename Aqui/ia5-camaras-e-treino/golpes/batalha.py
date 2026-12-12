"""Waterfall, Surf and Rain Dance in a controlled turn, then flee, SAVE and Continue."""

import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "lavender"))
from provas import ACTION, FIELD, Run, Services, battle, fingerprint, visit

USER, FOE = 0x020003D4, 0x02000460
STATS = {
    "ataque": (USER, 2),
    "defesa": (FOE, 4),
    "ataque_especial": (USER, 8),
    "defesa_especial": (FOE, 10),
}
SLOTS = (127, 240, 57)
NAMES = ("Waterfall", "Rain Dance", "Surf")


def party(svc):
    # The existing decoder follows the personality permutation and the encrypted attack block.
    return struct.unpack("<4H4B", svc.block(0x020365CC, 1)[2])


def check(rows, move):
    dmg = {name: row["dano"] for name, row in rows.items()}
    for name, row in rows.items():
        assert row["chuva"] == (move == 240)
        if move == 240:
            assert dmg[name] == 0
        elif name == ("ataque" if move == 127 else "ataque_especial"):
            assert dmg[name] > dmg["base"] > 0
        elif name == ("defesa" if move == 127 else "defesa_especial"):
            assert 0 < dmg[name] < dmg["base"]
        else:
            assert dmg[name] == dmg["base"]


def turn(run, slot, stat):
    c = run.c
    for target, offset in STATS.values():
        c.write16(target + offset, 100)
    if stat != "base":
        target, offset = STATS[stat]
        c.write16(target + offset, 200)
    # Keep the opponent alive and slower. Pressure and Confusion stay fixed.
    c.write16(FOE + 42, 300)
    c.write16(FOE + 46, 300)
    c.write16(FOE + 6, 15)
    c.write16(FOE + 32, 46)
    for i in range(4):
        c.write16(FOE + 12 + 2 * i, 93)
        c.write8(FOE + 37 + i, 15)
    assert c.read16(USER) == 260 and c.read16(FOE) == 150
    assert c.read16(USER + 12 + 2 * slot) == SLOTS[slot] and c.read16(0x0200034A) == 0
    pp = c.read8(USER + 37 + slot)
    run.press(1, wait=50)
    run.press((0, 16, 128)[slot], wait=25)
    run.press(1, wait=25)
    assert c.read16(0x02000298) == SLOTS[slot]
    for _ in range(240):
        if c.read8(0x020002AC) == 1 and fingerprint(run, (154, 126, 233, 151)) == ACTION:
            break
        c.frames(8, 0)
    else:
        raise AssertionError("Fim do primeiro turno")
    after = c.read8(USER + 37 + slot)
    assert after == pp - 2
    return dict(dano=300 - c.read16(FOE + 42), chuva=bool(c.read16(0x0200034A) & 1), pp=[pp, after])


def compare(core, rom, seed, out, slot):
    run = Run(core, rom, seed, out, FIELD)
    svc = Services(run)
    try:
        assert core.read8(core.read32(0x030052D0) + 30) & 7 == 2
        original = party(svc)
        assert original[2] == 57 and original[6] > 2
        for i in (0, 1):
            svc.native(0x0820E738, 0, SLOTS[i], i)
        before = party(svc)
        assert before[:3] == SLOTS and before[6:] == original[6:]
        assert visit(run, "Cerulean")
        battle(run, 150, "Cerulean")
        state = ctypes.create_string_buffer(core.state_size())
        assert core.get_state(state)
        rows = {}
        for stat in (*STATS, "base"):
            assert core.put_state(state)
            rows[stat] = turn(run, slot, stat)
        check(rows, SLOTS[slot])
        # Return from the control turn by navigating to RUN.
        run.press(16, wait=20)
        run.press(128, wait=20)
        run.press(1, wait=140)
        for _ in range(30):
            if run.unlocked():
                break
            run.press(2, wait=45)
        assert run.unlocked() and run.location() == (35, 74)
        after = list(before)
        after[4 + slot] -= 2
        assert list(party(svc)) == after
        digest = svc.save_and_continue(out / f"{SLOTS[slot]}.sav")
        assert list(party(svc)) == after
        return dict(
            golpe=SLOTS[slot],
            original=original,
            antes=before,
            controles=rows,
            apos_continue=after,
            save=digest,
        )
    finally:
        core.stop()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("core", type=Path)
    parser.add_argument("ed", choices=["Normal", "Hard"])
    parser.add_argument("rom", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    ed = args.ed
    core = ctypes.CDLL(str(args.core.resolve()))
    core.image.restype = ctypes.c_void_p
    core.state_size.restype = ctypes.c_size_t
    sha = sha256(args.rom.read_bytes()).hexdigest()
    manifest = ROOT / "mods/hoenn/gen1-4-area-paginas/manifest.json"
    assert json.loads(manifest.read_bytes())[ed]["rom_sha256"] == sha
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    folder = args.out / ed
    folder.mkdir(exist_ok=True, parents=True)
    report = dict(rom=sha, semente=sha256(seed.read_bytes()).hexdigest())
    for slot, name in enumerate(NAMES):
        row = compare(core, args.rom, seed, folder, slot)
        report[name] = row
        print(ed, name, [t["dano"] for t in row["controles"].values()], flush=True)
    (args.out / f"{ed}.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
