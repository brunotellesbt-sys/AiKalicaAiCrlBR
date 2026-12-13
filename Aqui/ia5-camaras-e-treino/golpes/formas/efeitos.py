"""Exercise three historical boss moves in a controlled mGBA turn, one encounter per edition."""

import argparse
import ctypes
import json
from pathlib import Path
import tempfile

from nativo import ROOT, EDITIONS, digest, expected_rom

MOVES = (324, 378, 485)
NAMES = ("Signal Beam", "Wring Out", "Synchronoise")
NORMAL, WATER, PSYCHIC = 1, 12, 15
CASES = (
    ((NORMAL, 300), (PSYCHIC, 300)),
    ((NORMAL, 300), (NORMAL, 150), (NORMAL, 75)),
    ((NORMAL, 300), (WATER, 300)),
)


def trial(run, index, target, hp):
    from batalha import USER, FOE, ACTION, fingerprint

    c = run.c
    assert c.read16(USER) == 260 and c.read16(FOE) == 150
    assert (c.read8(USER + 34), c.read8(USER + 35)) == (12, 5)
    assert c.read16(USER + 12 + 2 * index) == MOVES[index]
    c.write16(USER + 8, 100)
    c.write16(FOE + 10, 100)
    c.write16(FOE + 6, 15)
    c.write16(FOE + 42, hp)
    c.write16(FOE + 46, 300)
    c.write16(FOE + 32, 46)  # Pressure
    for i in (34, 35):
        c.write8(FOE + i, target)
    for i in range(4):
        c.write16(FOE + 12 + 2 * i, 93)
        c.write8(FOE + 37 + i, 15)
    pp = c.read8(USER + 37 + index)
    run.press(1, wait=50)
    run.press((0, 16, 128)[index], wait=25)
    run.press(1, wait=25)
    assert c.read16(0x02000298) == MOVES[index]
    for _ in range(240):
        if c.read8(0x020002AC) == 1 and fingerprint(run, (154, 126, 233, 151)) == ACTION:
            break
        c.frames(8, 0)
    else:
        raise AssertionError(("End of turn", index, target, hp))
    return dict(tipo_alvo=target, hp=hp, dano=hp - c.read16(FOE + 42), pp=[pp, c.read8(USER + 37 + index)])


def check(turns):
    assert set(turns) == set(NAMES)
    for name, conditions, pp in zip(NAMES, CASES, (15, 5, 10)):
        rows = turns[name]
        assert [(r["tipo_alvo"], r["hp"]) for r in rows] == list(conditions)
        assert all(r["pp"] == [pp, pp - 2] for r in rows)
    neutral, weak = [r["dano"] for r in turns["Signal Beam"]]
    assert weak > neutral > 0
    full, half, quarter = [r["dano"] for r in turns["Wring Out"]]
    assert full > half > quarter > 0
    miss, hit = [r["dano"] for r in turns["Synchronoise"]]
    assert miss == 0 and hit > 0


def main():
    from batalha import FIELD, Run, Services, battle, party, visit

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lib", type=Path)
    parser.add_argument("edition", choices=EDITIONS)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    ed = args.edition
    rom = args.folder / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    sha = digest(rom.read_bytes())
    assert sha == expected_rom(ed)
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    c = ctypes.CDLL(str(args.lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.state_size.restype = ctypes.c_size_t
    turns = {}
    with tempfile.TemporaryDirectory() as td:
        run = Run(c, rom, seed, Path(td), FIELD)
        try:
            svc = Services(run)
            for index, move in enumerate(MOVES):
                svc.native(0x0820E738, 0, move, index)
            assert party(svc)[:3] == MOVES
            assert visit(run, "Cerulean")
            battle(run, 150, "Cerulean")
            start = ctypes.create_string_buffer(c.state_size())
            assert c.get_state(start)
            for index, (name, conditions) in enumerate(zip(NAMES, CASES)):
                turns[name] = []
                for target, hp in conditions:
                    assert c.put_state(start)
                    turns[name].append(trial(run, index, target, hp))
                print(ed, name, turns[name], flush=True)
            check(turns)
        finally:
            c.stop()
    result = dict(rom=sha, semente=digest(seed.read_bytes()), turnos=turns)
    (args.folder / f"efeitos-{ed}.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
