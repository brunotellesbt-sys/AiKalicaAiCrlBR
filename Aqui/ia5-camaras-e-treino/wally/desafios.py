"""Dois encontros, mesma contagem de insígnias e níveis calculados na ROM."""

import json, sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "sem-bases"))
from prova import Run, bridge, FIELD, game, fast
from capturas import Services, BATTLE, screen

sys.path.insert(0, str(HERE.parent / "golpes/formas"))
from equipes import generate, ENEMY
from hashlib import sha256


def pokemon(svc, addr):
    sid = int.from_bytes(svc.block(addr, 0)[2][:2], "little") & 2047
    return [sid, svc.c.read8(addr + 84)]


def create(svc, sid, level):
    svc.native(0x081C7020)
    svc.c.write8(0x020365C4, 0)
    assert svc.native(0x0820EAA0, sid, level, 0) == 0


def flag(c, n, value):
    a = c.read32(0x030052CC) + 0x1E30 + n // 8
    mask = 1 << (n % 8)
    c.write8(a, c.read8(a) & ~mask | (mask if value else 0))


def badges(c, count):
    for i in range(24):
        flag(c, (0xB5D, 0x1AB0, 0x1040)[i % 3] + i // 3, i < count)


def sample(svc):
    c = svc.c
    sb = c.read32(0x030052CC)
    rows = []
    for place, trainer in ((0x0801, 1768), (0x5701, 1761)):
        c.write8(sb + 4, place >> 8)
        c.write8(sb + 5, place & 255)
        c.write8(0x030067D1, 0)
        for count, level in [
            (0, 5),
            (1, 14),
            (2, 15),
            (3, 24),
            (4, 25),
            (5, 36),
            (12, 5),
            (23, 100),
        ]:
            badges(c, count)
            assert svc.native(0x081749BC) == count
            create(svc, 260, level)
            size = generate(svc, 1903 + trainer, "WALLY")
            party = [pokemon(svc, ENEMY + i * 100) for i in range(size)]
            leader = trainer == 1761
            assert len(party) == min(count + (2 if leader else 1), 6)
            for sid, lv in party:
                assert (
                    max(1, level - (1 if leader else 5))
                    <= lv
                    <= min(100, level + (5 if leader else 2))
                )
            ace, actual = party[-1]
            assert ace == (280 if actual < 20 else 281 if actual < 30 else 282)
            if leader:
                assert actual == min(100, level + 5)
                assert all(v <= level + 4 for _, v in party[:-1])
            rows.append(dict(id=trainer, insignias=count, media=level, equipe=party))
    return rows


def run(c, ed, dest):
    cart, seed = game(ed)
    with TemporaryDirectory() as tmp:
        g = Run(c, cart, seed, Path(tmp), FIELD)
        try:
            fast(c)
            result = dict(
                rom_sha256=sha256(cart.read_bytes()).hexdigest(),
                casos=sample(Services(g)),
            )
            (dest / f"{ed}.json").write_text(json.dumps(result, indent=2) + "\n")
        finally:
            c.stop()


if __name__ == "__main__":
    run(bridge(Path(sys.argv[1])), sys.argv[2], Path(sys.argv[3]))
