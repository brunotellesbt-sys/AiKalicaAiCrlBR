"""Deslocamento em Surf, combate real e fuga na quadrícula lunar (99,35)."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
LUA = ROOT / "Aqui/provas-gen1-4/ia3/lua"
sys.path.insert(0, str(LUA))
from encontros import MOON, Run, bridge, probe

SYMBOLS = {
    "gMain": (0x030067D4, 0x43C),
    "gPlayerAvatar": (0x02001560, 40),
    "gBattleMons": (0x020003D4, 560),
    "gBattleTypeFlags": (0x020000C8, 4),
    "gBattleOutcome": (0x02000148, 1),
    "gBattlersCount": (0x020000CC, 1),
    "BattleMainCB2": (0x080853FC, 116),
    "gBattlerControllerFuncs": (0x030024FC, 16),
    "gActionSelectionCursor": (0x02000360, 4),
    "PlayerHandleChooseAction": (0x0805ECCC, 192),
}


def run(args):
    core = bridge(args.bridge)
    ed = args.ed
    cases = []
    with TemporaryDirectory() as td:
        tmp = Path(td)
        old = ROOT / f"Aqui/provas-ia2-gen1-4/Route106-Luffy1-{ed}-atalho.sav"
        late = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
        for species, seed in ((456, old), (457, late)):
            game = Run(core, args.rom.resolve(), seed, tmp, 0x081A7A31)
            try:
                game.warp(MOON, 34, 42)
                core.frames(80, 0)
                case = probe(game, SYMBOLS, ed, tmp, species)
                case.pop("frames")
                cases.append(dict(case, seed=sha256(seed.read_bytes()).hexdigest(), placed=True))
                print(ed, species, len(case["steps"]) - 1, case["end"], flush=True)
            finally:
                core.stop()
    return cases


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python sem -O")
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("rom", "bridge", "out"):
        parser.add_argument(key, type=Path)
    parser.add_argument("ed", choices=("Normal", "Hard"))
    args = parser.parse_args()
    report = dict(rom=sha256(args.rom.read_bytes()).hexdigest(), cases=run(args))
    (args.out / f"fauna-{args.ed}.json").write_text(json.dumps(report, separators=(",", ":")) + "\n")
