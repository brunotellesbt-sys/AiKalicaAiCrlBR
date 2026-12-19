"""Confirmar as duas batalhas e a liberação de Petalburg sem a captura."""

import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from desafios import (
    Run,
    Services,
    fast,
    bridge,
    FIELD,
    game,
    flag,
    badges,
    create,
    BATTLE,
    pokemon,
    ENEMY,
    screen,
)


def test(c, ed, city, dest):
    cart, seed = game(ed)
    with TemporaryDirectory() as tmp:
        g = Run(c, cart, seed, Path(tmp), FIELD)
        s = Services(g)
        fast(c)
        try:

            def var(n, v):
                c.write16(c.read32(0x30052CC) + 0x2198 + 2 * (n & 255), v)

            for f in (0xB5A, 0x1AB8, 0x304, 0x500 + 1761, 0x500 + 1768, 0x1041, 0x1049):
                flag(c, f, False)
            flag(c, 0x362, True)
            badges(c, 0 if city == "pet" else 2)
            for k in [0x4085, 0x4057, 0x40FD, 0x40F7]:
                var(k, 0)
            for i in [1761, 1768]:
                s.native(0x080B78C0, i)
            create(s, 260, 15)
            g.warp(*(((8, 1), 4, 108) if city == "pet" else ((87, 1), 29, 33)))
            c.frames(70, 0)
            g.press(64, 2, 20)

            for i in range(80):
                g.press(1, 2, 38)
                if i == (2 if city == "lily" else 0):
                    screen(c).save(dest / f"{city}.png")
                if c.read32(0x30067D8) == BATTLE:
                    party = [
                        pokemon(s, ENEMY + j * 100) for j in range(c.read8(0x020365C5))
                    ]
                    assert len(party) == (1 if city == "pet" else 4)
                    for j in range(120):
                        if c.read32(0x30067D8) == BATTLE:
                            if c.read32(0x30024FC) == 0x0805ED8D:
                                # Acelerar somente a vitória. A equipe inimiga já foi lida.

                                for off in (2, 6, 8):
                                    c.write16(0x20003D4 + off, 1300)
                            g.press(1, 2, 45)
                        elif g.unlocked() and (city != "pet" or g.var(0x4085) == 6):
                            break
                        else:
                            g.press(1, 2, 40)
                    assert g.unlocked() and c.read8(0x02000148) == 1
                    if city == "pet":
                        assert (g.var(0x4085), g.var(0x4057)) == (6, 3)
                    return dict(
                        equipe=party,
                        local=g.location(),
                        resultado=c.read8(0x02000148),
                        ginasio=g.var(0x4085),
                        cidade=g.var(0x4057),
                    )
            raise AssertionError(city)
        finally:
            c.stop()


if __name__ == "__main__":
    c = bridge(Path(sys.argv[1]))
    dest = Path(sys.argv[3])
    dest.mkdir(exist_ok=True)
    result = {place: test(c, sys.argv[2], place, dest) for place in ("pet", "lily")}
    (dest / "batalhas.json").write_text(json.dumps(result, indent=2) + "\n")
