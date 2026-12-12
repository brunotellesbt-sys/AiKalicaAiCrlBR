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
    BATTLE,
    BATTLE_MENU,
    DOWN,
    FIELD,
    GYMS,
    LEFT,
    MAIN,
    MOD,
    RIGHT,
    UP,
    A,
    Campaign,
    CounterTest,
    digest,
    play,
)

SEED = HERE.parent / "campanha-sete/FieryPath-Eren2-5.sav"
ROMS = json.loads((MOD / "gen1-4-campaign-v11/validation.json").read_bytes())


FIX = json.loads((MOD / "gen1-4-norman/validation.json").read_bytes())
AREAS = {
    "cidades": (
        1478,
        [
            (37, 2, 24, 25),
            (37, 2, 24, 23),
            (37, 2, 23, 24),
            (37, 5, 29, 15),
            (37, 5, 29, 13),
            (37, 5, 28, 14),
        ],
    ),
    "tunel": (1484, [(35, 81, 24, 12), (35, 81, 23, 9), (35, 82, 23, 16), (35, 82, 23, 14)]),
    "oeste": (1488, [(92, 53, 12, 14), (93, 9, 27, 26), (93, 9, 27, 24), (94, 2, 13, 61), (94, 2, 13, 59)]),
    "rotas": (1493, [(37, 21, 25, 9), (37, 24, 16, 17), (37, 26, 37, 11), (37, 33, 35, 11)]),
}
CONTROLS = {
    "primeira": "Route103-Hard.sav",
    "antiga": "Rustboro-Stone-Hard.sav",
    "vencido": "24-insignias/hard-24-insignias.sav",
}
PATCHED = {*CONTROLS, "norman", "rival", "torre", *AREAS, "vinte", "vinteum", "silph", "kanto8"}


COMBINED = json.loads((MOD / "gen1-4-norman/completa/validation.json").read_bytes())
TICKET = json.loads((MOD / "gen1-4-eon-ticket/recuperacao.json").read_bytes())
WORKSHOP = json.loads((MOD / "gen1-4-norman/completa/oficina.json").read_bytes())
JOINT = {
    "casa-antes",
    "casa",
    "alianca",
    "casa-depois",
    "junta",
    "revisita",
    "centro",
    "dupla",
    "brawly",
    "flannery",
}


GYM_BUILD = {
    ed: {"rom_sha256": sha}
    for ed, sha in json.loads((MOD / "gen1-4-norman/completa/lavaridge.json").read_bytes()).items()
}
REPLAY_196 = {"lava": "flannery", "petalburg": "pai", "steven": "visita"}


def manifest(stage):
    if stage in REPLAY_196:
        return GYM_BUILD
    if stage in ("pai", "visita", "clima"):
        return WORKSHOP
    if stage == "invisivel":
        return TICKET
    if stage in JOINT:
        return COMBINED
    return FIX if stage in PATCHED else ROMS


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
            # A vinheta de entrada de Mt. Moon pode durar mais que o warp.
            self.press(0, 240, 0)
            assert self.location() == loc and self.position() == point, (self.location(), self.position())
        if self.unlocked():
            self.press(key, 1, 18)
            self.press(A, wait=115)

    def press(self, *args, **kwargs):
        super().press(*args, **kwargs)
        if (
            getattr(self, "remaining", None)
            and self.c.read32(MAIN) == BATTLE
            and self.c.read32(0x030024FC) == BATTLE_MENU
            and self.c.read16(0x0200081A) == self.remaining[0]
        ):
            trainer = self.remaining.pop(0)
            self.steps.append({"treinador_seguinte": trainer, "entrada": len(self.inputs)})
            self.capture(f"trio-{trainer}")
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
        self.remaining = [589, 590] if trainer == 588 else []
        self.in_museum = trainer == 20
        result = self.fight(name)
        assert result["resultado"] == 1 and result["treinador"] == trainer, (name, result["treinador"])
        assert not self.in_museum and not self.remaining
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

    def capture(self, name):
        if name in ("dupla-luta", "archie-luta"):
            # O ID do treinador B fica desalinhado em gTrainerBattleParameter.
            opponent = self.c.read8(0x02000829) | self.c.read8(0x0200082A) << 8
            partner = self.c.read16(0x02000846)
            assert (opponent, partner) == ((514, 1623) if name == "dupla-luta" else (1549, 1624)), (
                opponent,
                partner,
            )
            self.steps[-1].update(oponente_b=opponent, parceiro=partner)
        if name == "ginasio-4-aberto":
            # O controle de campo em Petalburg volta depois de mudar o ID.
            self.press(0, 180, 0)
            assert self.unlocked()
        super().capture(name)

    def steven(self, tag, expected):
        assert self.location() == (14, 7)
        coords = []
        for j in range(0x02001590, 0x02001590 + 36 * 16, 36):
            if self.c.read8(j) & 1 and self.c.read8(j + 8) == 1:
                assert self.c.read16(j + 4) == 134
                coords.append([self.c.read16(j + 16) - 7, self.c.read16(j + 18) - 7])
        assert coords == expected, (tag, coords, expected)
        assert sum(n for item, n in CounterTest(self).slots(2) if item == 683) == 1
        if tag != "reaberta":
            self.capture(tag)
        self.steps[-1].update(steven=coords, oculto=self.flag(0x3C7), casa=self.var(0x40C6))

    def leader(self, index, point, key=UP):
        self.heal()
        self.door(index, False)
        before = self.badges()
        if index == 4:
            assert self.var(0x4085) == 6
        self.challenge(self.location(), point, key)
        report = self.fight(f"lider-{index}-1")
        assert report["resultado"] == 1 and report["treinador"] == GYMS[index]["leader"]
        assert self.badges() == before + 1
        self.checkpoint(f"insignia-{before + 1}")


def previous(stage, order):
    stage = REPLAY_196.get(stage, stage)
    if stage in CONTROLS:
        return None
    first, last = ("lua", "devon") if order == "A" else ("devon", "lua")
    return {
        "inicio": None,
        first: "inicio/viajante-10.sav",
        last: f"{first}/insignia-12.sav",
        "eren": f"{last}/insignia-13.sav",
        "cassino": "eren/insignia-14.sav",
        "tempo": "cassino/rocket-1505.sav",
        "kanto": "tempo/viajante-13.sav",
        "magma": "kanto/insignia-17.sav",
        "submarino": "magma/insignia-18.sav",
        "repeticao": "submarino/matt.sav",
        "norman": "submarino/matt.sav",
        "rival": "norman/insignia-19.sav",
        "torre": "rival/reencontro-0.sav",
        "cidades": "torre/resgate.sav",
        "tunel": "cidades/incursao-1483.sav",
        "oeste": "tunel/incursao-1487.sav",
        "rotas": "oeste/incursao-1492.sav",
        "vinte": "rotas/incursao-1496.sav",
        "vinteum": "vinte/reencontro-1.sav",
        "silph": "vinteum/reencontro-2.sav",
        "kanto8": "silph/silph.sav",
        "pai": "submarino/matt.sav",
        "visita": "dupla/dupla.sav",
        "clima": "alianca/archie.sav",
        "junta": "submarino/matt.sav",
        "revisita": "kanto8/insignia-23.sav",
        "centro": "revisita/escada.sav",
        "dupla": "centro/trio.sav",
        "casa-antes": "centro/trio.sav",
        "casa": "dupla/dupla.sav",
        "invisivel": "dupla/dupla.sav",
        "alianca": "casa/dive.sav",
        "casa-depois": "alianca/archie.sav",
        "brawly": "devon/chimney.sav",
        "flannery": "eren/viajante-2.sav",
    }[stage]


def run(g, stage, order):
    stage = REPLAY_196.get(stage, stage)
    if stage in CONTROLS:
        assert order == "A"

        def rod():
            return sum(n for item, n in CounterTest(g).slots(4) if item == 710)

        if stage == "primeira":
            assert g.var(0x4085) == 0 and rod() == 0
            g.door(4, False)
            g.face((8, 1), (4, 108))
            tutorial(g)
            assert rod() == 1
        else:
            won = stage == "vencido"
            assert g.flag(0xB61) == won and g.var(0x4085) == 7
            if won:
                g.door(4, False)
            else:
                # A missão de Rustboro ainda bloqueia a rua neste save antigo.
                g.locate((8, 1), (4, 3))
            assert g.var(0x4085) == (7 if won else 6)
            g.checkpoint(stage)
    elif stage == "inicio":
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
    elif stage == "cassino":
        g.hint(5, "cassino")
        for floor in (4, 5):
            g.heal()
            points = [(8, 10), (8, 8), (7, 9), (9, 9)]
            if floor == 5:
                points.append((6, 10))
            for trainer, point in enumerate(points, 1497 + 4 * (floor - 4)):
                g.challenge((78, floor), point)
                g.win(f"rocket-{trainer}", trainer, [0x500 + trainer])
    elif stage == "tempo":
        g.hint(5, "instituto")
        g.heal()
        g.face((32, 1), (5, 6), LEFT)
        g.win("shelly", 32, [0x520])
        assert g.var(0x40B3) >= 1
        g.door(5, True)
        g.port(0 if order == "A" else 1)
        g.leader(5, (15, 3))
        g.heal()
        g.traveler(13, DOWN, (73, 0, 3, 6))
    elif stage == "kanto":
        g.hint(9, "cerulean")
        g.heal()
        g.face((37, 3), (33, 7))
        g.win("ladrao", 1109, [0x500 + 1109, 0x116F])
        g.face((37, 43), (12, 16))
        g.win("ponte", 1110, [0x500 + 1110])
        assert g.var(0x416B) == 1
        g.hint(9, "celadon")
        g.heal()
        g.face((35, 45), (19, 5))
        g.win("giovanni", 1102, [0x183C])
        for index in (9, 10) if order == "A" else (10, 9):
            g.leader(9, (9, 6), LEFT) if index == 9 else g.leader(10, (5, 3))
    elif stage == "magma":
        g.hint(7, "magma")
        g.heal()
        g.face((24, 91), (16, 22))
        g.win("magma", 601, [0x6F])
        g.door(7, True)
        g.port(3 if order == "A" else 2)
        g.leader(7, (8, 3))
    elif stage == "submarino":
        g.hint(4, "aqua")
        g.face((0, 1), (28, 14))
        g.capture("entrevista")
        g.chat()
        assert g.location() == (9, 9) and g.var(0x4058) == 2 and g.var(0x40A0) == 1
        g.capture("chegada")
        for _ in range(3):
            if g.position()[1] == 13:
                break
            g.walk(UP)
        for _ in range(6):
            if not g.unlocked():
                break
            g.walk(LEFT)
        g.capture("roubo")
        g.chat()
        assert g.var(0x40A0) == 2 and g.flag(0x61)
        g.checkpoint("roubo")
        g.heal()
        g.face((24, 25), (24, 19), LEFT)
        g.win("matt", 30, [0x70])
    elif stage == "repeticao":
        g.heal()
        assert g.var(0x4057) == 3 and g.var(0x4085) == 10
        g.door(4, False)
        g.face((8, 1), (4, 3))
        tutorial(g)
    elif stage in ("norman", "junta", "pai"):
        assert g.var(0x4057) == 3 and g.var(0x4085) == 10
        g.leader(4, (4, 3))
        assert g.var(0x4085) == 7
    elif stage == "rival":
        g.reunion(0)
    elif stage == "torre":
        g.hint(11, "torre")
        g.heal()
        g.face((35, 45), (20, 6))
        g.capture("scope")
        g.chat()
        assert g.flag(0x1814)
        g.locate((35, 93), (11, 14))
        g.walk(DOWN)
        g.capture("fantasma")
        g.win("marowak", 0)
        assert g.var(0x4159) == 1
        for trainer, point in enumerate([(10, 10), (12, 8), (10, 6)], 1123):
            g.challenge((35, 94), point, RIGHT if trainer == 1124 else LEFT)
            g.win(f"torre-{trainer}", trainer, [0x500 + trainer])
        g.face((35, 94), (11, 5))
        g.capture("fuji")
        g.chat()
        assert g.flag(0x19F5)
        g.checkpoint("resgate")

    elif stage in AREAS:
        first, points = AREAS[stage]
        g.hint(11, stage)
        g.heal()
        for trainer, (group, num, x, y) in enumerate(points, first):
            g.challenge((group, num), (x, y), RIGHT if trainer == 1485 else UP)
            g.win(f"incursao-{trainer}", trainer, [0x500 + trainer])
    elif stage in ("vinte", "vinteum"):
        if (order == "A") == (stage == "vinte"):
            g.leader(11, (6, 5))
        else:
            g.leader(12, (7, 14))
        if stage == "vinte":
            g.heal()
            g.traveler(12, DOWN, (31, 0, 3, 6))
            g.reunion(1)
        else:
            g.reunion(2)

    elif stage == "silph":
        g.hint(13, "silph")
        g.heal()
        g.face((35, 51), (22, 20), DOWN)
        g.capture("cartao")
        g.chat()
        assert g.flag(0x1984)
        g.face((35, 57), (5, 18))
        g.chat()
        assert g.flag(0x1A2B)
        g.capture("porta")
        for _ in range(5):
            if not g.unlocked():
                break
            g.walk(UP)
        assert g.position() == (5, 15)
        g.win("silph", 1103, [0x181B])
    elif stage == "kanto8":
        for index in (13, 15) if order == "A" else (15, 13):
            g.leader(index, (14, 12) if index == 13 else (2, 3))

    elif stage == "revisita":
        g.door(4, False)
        assert g.var(0x4085) == 7 and g.flag(0xB61)
        g.hint(6, "centro")
        g.heal()
        g.face((14, 9), (14, 2), LEFT)
        g.win("escada", 116, [0xBF])
    elif stage == "centro":
        assert g.var(0x409F) == 1
        g.walk(LEFT)
        g.walk(UP)
        assert g.location() == (14, 10)
        g.capture("desafio")
        g.win("trio", 588, [0x500 + 588, 0x500 + 589, 0x500 + 590])
        assert g.var(0x409F) == 2

    elif stage == "dupla":
        g.heal()
        g.face((14, 10), (2, 8), LEFT)
        g.chat()
        g.press(LEFT, 1, 18)
        g.press(A, wait=126)
        g.press(A, wait=220)
        g.capture("pergunta")
        g.press(A, wait=220)
        for b in (A, A, DOWN, A, A, DOWN, A, A, A):
            g.press(b, wait=60)
        assert [g.c.read8(0x02036534 + i) for i in range(3)] == [1, 2, 3]
        g.capture("selecao")
        g.press(A, wait=60)
        g.win("dupla", 734, [0x35E, 0x75])
        assert g.var(0x409F) == 3
    elif stage in ("casa-antes", "casa-depois"):
        assert g.flag(0x3C7)
        g.locate((0, 6), (19, 11))
        g.walk(UP)
        assert g.unlocked()
        g.steven("ausente", [])
        g.checkpoint("ausente")
    elif stage in ("casa", "invisivel", "visita"):
        g.hint(6, "fundo")
        g.locate((0, 6), (19, 11))
        g.walk(UP)
        g.press(0, 230, 0)
        assert not g.unlocked() and not g.flag(0x3C7) and g.var(0x40C6) == 1
        visible = stage in ("casa", "visita")
        g.steven("conversa", [[3, 6]] if visible else [])
        g.chat()
        assert g.var(0x40C6) == 2 and g.flag(0x7B)
        g.steven("retorno", [[6, 5]] if visible else [])
        g.checkpoint("dive")
        g.steven("reaberta", [[6, 5]] if visible else [])
    elif stage == "alianca":
        g.heal()
        g.locate((24, 36), (17, 43))
        g.walk(UP)
        g.capture("kyogre")
        g.win("archie", 1548, [0x81, 0x3C7])
        assert g.var(0x40A2) == 1 and g.location() == (0, 43)
    elif stage == "clima":
        assert g.flag(0x81) and g.flag(0x3C7)
        g.hint(6, "proxima")
        g.checkpoint("clima")
    elif stage in ("brawly", "flannery"):
        initial = g.var(0x4085)
        if stage == "brawly":
            g.leader(1, (4, 4))
        else:
            g.leader(3, (13, 10))
        assert g.var(0x4085) == initial
    else:
        raise ValueError(stage)


def tutorial(g):
    g.capture("conversa")
    seen = False
    for _ in range(300):
        if g.unlocked() and g.var(0x4085) == 6:
            break
        g.press(A, wait=65)
        if not seen and g.c.read32(MAIN) == BATTLE and g.var(0x4085) == 1:
            g.press(0, 370, 0)
            g.capture("demonstracao")
            seen = True
    assert seen and g.unlocked() and g.var(0x4085) == 6 and g.location() == (8, 1)
    g.checkpoint("wally")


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
    assert sha == manifest(a.stage)[a.edition]["rom_sha256"]
    c = ctypes.CDLL(str(a.bridge.resolve()))
    c.read32.restype = ctypes.c_uint32
    c.image.restype = ctypes.c_void_p
    root = a.output / f"{a.edition}-{a.order}"
    prev = previous(a.stage, a.order)
    seed = root / prev if prev else SEED
    if a.stage in CONTROLS:
        seed = HERE.parent / CONTROLS[a.stage]
    with TemporaryDirectory() as tmp:
        g = Journey(c, a.rom.resolve(), seed, Path(tmp), FIELD)
        try:
            g.inputs = []
            g.steps = []
            g.output = root / a.stage
            g.output.mkdir(exist_ok=True, parents=True)
            g.meta = {
                "edicao": a.edition,
                "ordem": a.order,
                "trecho": a.stage,
                "rom_sha256": sha,
                "bateria": prev or seed.name,
                "bateria_sha256": digest(seed.read_bytes()),
            }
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
