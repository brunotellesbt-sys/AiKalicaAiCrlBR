"""Campanha contínua da Gen 1–4 no mGBA, com SAVE e reinício a cada marco."""

import argparse
import ctypes
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "campanha-portos"))
from jornada import (
    A,
    UP,
    DOWN,
    RIGHT,
    LEFT,
    MAIN,
    BATTLE,
    BATTLE_MENU,
    FIELD,
    GYMS,
    MOD,
    Campaign,
    digest,
    play,
)

SEED = HERE.parent / "campanha-sete/FieryPath-Eren2-5.sav"
ROMS = json.loads((MOD / "gen1-4-campaign-v11/validation.json").read_bytes())


class Journey(Campaign):
    def state(self):
        return dict(**super().state(), geometria=self.var(0x40DC))

    def face(self, loc, point, key=UP):
        self.locate(loc, point)
        self.press(key, 1, 18)
        self.press(A, wait=115)

    def challenge(self, loc, point, key=UP):
        # O treinador pode ver o jogador assim que o mapa carrega.
        self.steps.append({"posicionar": [*loc, *point], "entrada": len(self.inputs)})
        assert self.unlocked()
        try:
            self.warp(loc, *point)
        except AssertionError:
            assert self.location() == loc and self.position() == point and not self.unlocked()
        if self.unlocked():
            self.press(key, 1, 18)
            self.press(A, wait=115)

    def press(self, *args, **kwargs):
        super().press(*args, **kwargs)
        if (
            getattr(self, "in_museum", False)
            and self.c.read32(MAIN) == BATTLE
            and self.c.read32(0x030024FC) == BATTLE_MENU
            and self.c.read16(0x0200081A) == 21
        ):
            self.in_museum = False
            self.steps.append({"segundo_treinador": 21, "entrada": len(self.inputs)})
            self.capture("museu-segundo")

    def win(self, name, trainer, flags=()):
        self.in_museum = trainer == 20
        result = self.fight(name)
        assert result["resultado"] == 1 and result["treinador"] == trainer, (name, result["treinador"])
        assert not self.in_museum
        for f in flags:
            assert self.flag(f), (name, hex(f))
        self.checkpoint(name)

    def hint(self, index, tag):
        gym = GYMS[index]
        loc = divmod(gym["city_id"], 256)
        x, y = gym["entrance"]
        self.locate(loc, (x, y + 1))
        for _ in range(3):
            self.walk(UP)
            if not self.unlocked():
                break
        assert self.location() == loc and not self.unlocked()
        self.capture("guia-" + tag)
        self.press(A, wait=110)
        self.capture("pista-" + tag)
        self.chat()

    def leader(self, index, point):
        self.heal()
        self.door(index, False)
        before = self.badges()
        self.challenge(self.location(), point)
        report = self.fight(f"lider-{index}-1")
        assert report["resultado"] == 1 and report["treinador"] == GYMS[index]["leader"]
        assert self.badges() == before + 1
        self.checkpoint(f"insignia-{before + 1}")


def previous(stage, order):
    first, last = ("lua", "devon") if order == "A" else ("devon", "lua")
    return {
        "inicio": None,
        first: "inicio/viajante-10.sav",
        last: f"{first}/insignia-12.sav",
        "eren": f"{last}/insignia-13.sav",
        "cassino": "eren/insignia-14.sav",
        "kanto": "cassino/viajante-13.sav",
        "magma": "kanto/insignia-17.sav",
    }[stage]


def run(g, stage, order):
    if stage == "inicio":
        play(g, "inicio", order == "B")
    elif stage == "lua":
        g.hint(8, "lua")
        g.heal()
        for trainer, point in enumerate([(12, 21), (18, 28), (35, 13), (37, 22)], 1105):
            g.challenge((35, 3), point)
            g.win(f"lua-{trainer}", trainer, [0x500 + trainer])
        g.face((35, 3), (13, 12))
        g.win("miguel", 933, [0x500 + 933])
        g.face((35, 3), (13, 8))
        g.capture("fossil")
        g.chat()
        assert g.flag(0x1165)
        g.checkpoint("escolha")
        g.leader(8, (6, 6))
    elif stage == "devon":
        g.hint(1, "carta")
        g.heal()
        g.face((24, 10), (7, 9))
        g.capture("steven")
        g.chat()
        assert g.flag(0xBD)
        g.checkpoint("carta")
        g.hint(1, "museu")
        g.face((9, 0), (5, 6))
        g.chat()
        g.face((9, 8), (13, 7))
        g.win("museu", 20, [0x514, 0x515, 0x95])
        g.hint(1, "chimney")
        g.face((24, 12), (13, 7))
        g.win("chimney", 602, [0x8B])
        g.leader(1, (4, 4))
    elif stage == "eren":
        g.heal()
        g.traveler(2, UP, (37, 36, 9, 0))
        g.leader(3, (13, 10))


def main():
    if not __debug__:
        raise RuntimeError("Execute sem -O para manter as verificações.")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=("Hard", "Normal"))
    p.add_argument("order", choices=("A", "B"))
    p.add_argument("stage")
    p.add_argument("rom", type=Path)
    p.add_argument("bridge", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    sha = digest(a.rom.read_bytes())
    assert sha == ROMS[a.edition]["rom_sha256"]
    c = ctypes.CDLL(str(a.bridge.resolve()))
    c.read32.restype = ctypes.c_uint32
    c.image.restype = ctypes.c_void_p
    root = a.output / f"{a.edition}-{a.order}"
    prev = previous(a.stage, a.order)
    seed = root / prev if prev else SEED
    with TemporaryDirectory() as tmp:
        g = Journey(c, a.rom.resolve(), seed, Path(tmp), FIELD)
        try:
            g.inputs = []
            g.steps = []
            g.output = root / a.stage
            g.output.mkdir(exist_ok=True, parents=True)
            g.meta = dict(
                edicao=a.edition,
                ordem=a.order,
                trecho=a.stage,
                rom_sha256=sha,
                bateria=prev or SEED.name,
                bateria_sha256=digest(seed.read_bytes()),
            )
            g.fast_text()
            g.capture("partida")
            assert g.state()["geometria"] == 11, g.state()
            run(g, a.stage, a.order)
            g.write()
        except Exception:
            g.photo("falha")
            g.write()
            raise
        finally:
            c.stop()


if __name__ == "__main__":
    main()
