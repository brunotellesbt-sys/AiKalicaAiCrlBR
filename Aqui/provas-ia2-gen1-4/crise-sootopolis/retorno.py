"""Abre cada gravação do Hall da Fama do #200 na v12 do #205 e salva em casa."""

import json
import struct

from resgate import ROOT, Rescue, execute

# isort: split
from conferir_crise import flags
from conferir_resgate import block, chain, check, slots
from seguir import MOD
from verificar_v11 import check_flash

BUILD = json.loads((MOD / "gen1-4-surf-v12/manifest.json").read_bytes())


def validate(raw, step, last, *, previous_version=11, second_title=None):
    check_flash(raw, step)
    backup, active = slots(raw)
    check(backup == last and active[0] == last[0] + 1, "continuidade da v12")
    old = block(last[1])
    new = block(active[1])
    for b, version in [(old, previous_version), (new, 12)]:
        check(struct.unpack_from("<H", b, 0x2198 + 2 * 0xDC)[0] == version, "geometria")
        check(flags(b, 0x1050) and flags(b, 0x1051), "seletiva")
        check(struct.unpack_from("<H", b, 0x2198 + 2 * 0xFE)[0] == 7, "Galactic")
    for k in [0xB5A, 0x1AC2, *range(0x500 + 1570, 0x500 + 1589)]:
        if k == second_title:
            check(not flags(old, k) and flags(new, k), "segundo título")
        else:
            check(flags(old, k) == flags(new, k), hex(k))
    for slot in (last, active):
        key = struct.unpack_from("<H", slot[1], 0xB4)[0]
        bag = struct.iter_unpack("<HH", block(slot[1])[0x560 : 0x560 + 4 * 620])
        check(
            sorted((i, q ^ key) for i, q in bag if 792 <= i <= 794) == [(792, 1), (793, 1), (794, 1)],
            "recompensas",
        )
    return active


def run(g):
    print("Chegada", g.location(), g.position(), g.unlocked(), g.var(0x40DC), flush=True)
    assert g.location() == (1, 1) and g.position() == (6, 6) and g.var(0x40DC) == 12
    assert g.flag(0xB5A if g.meta["ordem"] == "A" else 0x1AC2)
    g.checkpoint("pos-jogo")


def verify(read, edition, order):
    screens = chain(
        read,
        edition,
        order,
        ROOT / "hall",
        "hall.sav",
        [("pos-jogo", [1, 1], [6, 6], 4, 8)],
        build=BUILD,
        validate=validate,
    )
    check(screens["partida"]["tela"]["grupo_numero"] == [1, 1], order)


if __name__ == "__main__":
    execute(run, ROOT / "hall", "hall.sav", Rescue, build=BUILD, validate=validate)
