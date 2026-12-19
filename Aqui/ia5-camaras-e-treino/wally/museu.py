"""Entrada, conversa e evolução no mGBA. Usar só uma partida descartável."""

from pathlib import Path
import json
import sys
from tempfile import TemporaryDirectory

from desafios import Run, Services, FIELD, game, bridge, screen, fast, create, flag

CITY, ROOM = (0, 13), (96, 11)
AUGURITE, GIFT = 795, 0x1054


def visit(c, edition, dest):
    cart, seed = game(edition)
    dest.mkdir(exist_ok=True)
    with TemporaryDirectory() as tmp:
        g = Run(c, cart, seed, Path(tmp), FIELD)
        try:
            s = Services(g)
            fast(c)

            def shot(tag):
                screen(c).save(dest / (tag + ".png"))

            def push(key=1):
                g.press(key, 2, 62)

            def finish():
                for _ in range(27):
                    if g.unlocked():
                        return
                    push()
                raise AssertionError((g.location(), g.position()))

            def wallet():
                return c.read32(0x30052CC) + 0x490

            def balance():
                return s.native(0x0819A7A0, wallet())

            def award():
                return (s.native(0x08168450, AUGURITE), s.native(0x0811EA68, GIFT))

            for loc, x, y, tag in [
                ((0, 29), 23, 19, "ponte"),
                (CITY, 1, 23, "divisa"),
                (CITY, 17, 20, "ginasio"),
                (CITY, 6, 23, "fachada"),
            ]:
                g.warp(loc, x, y)
                c.frames(75, 0)
                shot(tag)
            flag(c, GIFT, False)
            assert award() == (0, 0)
            result = {}
            for amount, answer, expected in [(99, 1, 99), (100, 2, 100), (100, 1, 0)]:
                s.native(0x0819A7B4, wallet(), amount)
                assert balance() == amount
                g.press(64, 23, 210)
                assert g.location() == ROOM
                if amount == 99:
                    shot("bilheteria")
                push(answer)
                finish()
                c.frames(130, 0)
                print(amount, answer, g.location(), g.position(), balance(), flush=True)
                assert balance() == expected and g.location() == (
                    CITY if expected else ROOM
                )
                result[f"{amount}-{'sim' if answer == 1 else 'nao'}"] = expected
            g.walk("up", 4)
            g.walk("right", 2)
            g.press(64, 2, 15)
            for i in range(3):
                push()
                if i == 0:
                    shot("pergunta")
                    push(2)
                else:
                    push()
                    if i == 1:
                        shot("historia")
                finish()
                pair = award()
                print(i, pair, flush=True)
                assert pair == ((1, 1) if i else (0, 0))
                result[("recusa", "historia", "repeticao")[i]] = pair
            g.walk("left", 2)
            g.walk("down", 4)
            g.press(128, 22, 230)
            assert g.location() == CITY and g.position() == (6, 23)
            create(s, 123, 12)
            # Três parâmetros adicionais nulos para GetEvolutionTargetSpecies.
            stub = 0x0203B060
            for i, v in enumerate(
                bytes.fromhex(
                    "10b582b0002300930193034c00f002f802b010bd2047c046f1911c08"
                )
            ):
                c.write8(stub + i, v)
            evo = [
                s.native(stub, 0x020365CC, mode, item)
                for mode, item in [(3, AUGURITE), (2, AUGURITE), (3, 80)]
            ]
            assert evo == [900, 900, 0], evo
            result["scyther"] = evo
            (dest / "registro.json").write_text(json.dumps(result, indent=2) + "\n")
        finally:
            c.stop()


if __name__ == "__main__":
    visit(bridge(Path(sys.argv[1])), sys.argv[2], Path(sys.argv[3]))
