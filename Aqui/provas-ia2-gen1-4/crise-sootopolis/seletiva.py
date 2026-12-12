"""Disputa a seletiva de campanha e volta ao mesmo guarda da Galactic."""

from titas import ROOT, SHIP, Rescue, execute, stage

# isort: split
from jornada import roster
from seguir import BATTLE, BATTLE_MENU, FIELD, MAIN, RIGHT, UP

FRONTIER = (26, 4)
HALL = (83, 21)


class Qualifier(Rescue):
    rounds = None

    def start_round(self, entry):
        assert 1801 <= entry["treinador"] <= 1806
        self.capture(f"rodada-{len(self.rounds)}")

    def press(self, *args, **kwargs):
        super().press(*args, **kwargs)
        if self.rounds is None:
            return
        callback = self.c.read32(MAIN)
        active = self.rounds and "resultado" not in self.rounds[-1]
        if callback == BATTLE and self.c.read32(0x030024FC) == BATTLE_MENU and not active:
            trainer = self.c.read16(0x0200081A)
            self.rounds.append(
                {"treinador": trainer, "equipe": roster(self.c), "adversarios": roster(self.c, True)}
            )
            self.start_round(self.rounds[-1])
        elif callback == FIELD and active:
            self.rounds[-1]["resultado"] = self.c.read8(0x02000148)
            print(
                "Rodada",
                len(self.rounds),
                self.rounds[-1]["treinador"],
                self.rounds[-1]["resultado"],
                flush=True,
            )


def seletiva(g):
    stage(g, 8)
    assert not g.flag(0x1050) and not g.flag(0x1051)
    g.locate(FRONTIER, (26, 67))
    g.walk(UP)
    g.press(0, 150, 0)
    assert not g.unlocked() and set(map(str, range(26, 31))) <= g.actors().keys()
    g.capture("convite")
    g.rounds = []
    report = g.fight("seletiva")
    report["rodadas"] = g.rounds
    g.rounds = None
    assert g.location() == FRONTIER and g.position() == (26, 67)
    assert g.flag(0x1050) and g.flag(0x1051) and g.var(0x40DB) == 3
    g.checkpoint("campeao")
    assert g.flag(0x1050) and g.flag(0x1051) and g.var(0x40DB) == 3
    g.face(SHIP, (36, 3), RIGHT)
    g.press(0, 100, 0)
    g.capture("guarda")
    result = g.fight("comporta")
    assert result["treinador"] == 1588 and result["resultado"] == 1
    assert g.location() == HALL and g.position() == (15, 34)
    g.checkpoint("prisao")
    stage(g, 8)


if __name__ == "__main__":
    execute(seletiva, ROOT / "titas", "navio.sav", Qualifier)
