"""Play the Gen 1–4 campaign checkpoints through mGBA's controller."""

import argparse
import ctypes
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE.parent / "salas-de-evento"), str(ROOT / "tools/hoenn")]
from build_gen1_4_rival_reunions import FIRST_TRAINER, STOPS, TEAMS
from build_gen1_4_third_rival import HERO_TEAMS, SITES
from jogar import FIELD, Game, digest, place_outside

sys.path.insert(0, str(ROOT / "mods/hoenn/gen1-4-dewford-training"))
from test_counter import BAG, CounterTest

MOD = ROOT / "mods/hoenn"
GYMS = json.loads((MOD / "gen1-4-third-rival-gates/validation.json").read_bytes())["gyms"]
LEADERS = {
    r["interior"][1] + 16: r["walked_route"][-1]
    for r in (
        json.loads(p.read_bytes()) for p in (ROOT / "Aqui/provas-gen1-4/ia4/ginasios/Hard").glob("*.json")
    )
}
SEEDS = {
    "inicio": "campanha-sete/FieryPath-Eren2-5.sav",
    "meio": "quatro-encontros/Rota18-antes-Eren3.sav",
    "final": "quatro-encontros/BerryMaster-antes-Eren4.sav",
    "pos": "24-insignias/hard-24-insignias.sav",
}
SEEDS.update(
    hoenn=SEEDS["pos"],
    solo=SEEDS["pos"],
    kanto="../ia6-kanto/saves/normal-creation-antes-de-arceus.sav",
    red="../ia5-protagonista/saves/normal-creation-antes-de-arceus.sav",
)
A, B, RIGHT, LEFT, UP, DOWN = 1, 2, 16, 32, 64, 128
MAIN = 0x030067D8
BATTLE = 0x080853FD
PARTY = 0x020365CC
ACTIVE = 0x020003D4
BATTLE_MENU = 0x0805ED8D
MOVES_MENU = 0x0805DC99
PORT_TAG = 0x6D40
WATER = frozenset(
    (7, 8, 9, 60, 61, 62, 118, 119, 120, 121, 129, 130, 131, 134, 171, 183, 184, 186)
) | frozenset((194, 195, 223, 226, 230, 258, 259, 260, 270, 271, 272, 350, 393, 394, 395))


def roster(c, enemy=False):
    start = PARTY + 600 * int(enemy)
    result = []
    for i in range(6):
        addr = start + 100 * i
        if not c.read16(addr + 88):
            continue
        personality = c.read32(addr)
        key = personality ^ c.read32(addr + 4)

        def subdata(index, addr=addr, personality=personality, key=key):
            offset = addr + 32 + 12 * c.read8(0x08AAEE30 + 24 * index + personality % 24)
            return [c.read16(offset + j) ^ ((key >> (8 * (j % 4))) & 65535) for j in range(0, 12, 2)]

        species = subdata(0)[0] & 0x7FF
        # After a blackout, even empty player slots can carry calculated HP.
        if not enemy and species == 0:
            continue
        moves = subdata(1)[:4]
        result.append(
            {
                "especie": species,
                "nivel": c.read8(addr + 84),
                "ps": c.read16(addr + 86),
                "maximo": c.read16(addr + 88),
                "golpes": moves,
            }
        )
    return result


def choose(c):
    moves = {
        c.read16(ACTIVE + 12 + i * 2): i
        for i in range(4)
        if c.read8(ACTIVE + 37 + i) and c.read16(ACTIVE + 12 + i * 2)
    }
    enemy = c.read16(ACTIVE + 140)
    # Adapt to common immunities, Water Absorb and double resistances.
    if 317 in moves and enemy in (12, 123, 193, 167, 214, 204, 176, 198, 215, 225, 361, 363, 459, 131, 425):
        return moves[317]
    # Water species for which the controller prefers a physical attack.
    if enemy in WATER:
        priorities = (89, 249, 36, 44, 124, 58, 57)
    elif enemy in (143, 113, 242, 20, 217):
        priorities = (249, 89, 57, 36)
    elif enemy in (43, 44, 45, 1, 2, 3, 102, 103, 252, 253, 254, 285, 286, 357, 330, 149, 148, 147, 373):
        priorities = (58, 124, 36, 89, 57)
    else:
        priorities = (57, 89, 58, 36, 124, 249, 44, 16, 10)
    return next((moves[m] for m in priorities if m in moves), next(iter(moves.values()), 0))


class Campaign(Game):
    def state(self):
        return dict(
            **self.progress(),
            portos=self.c.read16(self.c.read32(0x030052D0) + 0x9A),
            viajantes=self.var(0x40FF),
            porygon=self.var(0x4083),
            reencontros=self.var(0x407F),
        )

    def badges(self):
        return sum(v.bit_count() for v in self.progress()["insignias"])

    def locate(self, loc, point):
        self.steps.append({"posicionar": [*loc, *point], "entrada": len(self.inputs)})
        place_outside(self, tuple(loc), *point, dialogue=True)
        assert self.unlocked() and self.location() == tuple(loc) and self.position() == tuple(point)

    def capture(self, name):
        self.steps.append({"tela": self.photo(name), "estado": self.state()})
        print(
            name,
            self.location(),
            self.position(),
            self.badges(),
            hex(self.state()["portos"]),
            hex(self.var(0x40FF)),
            flush=True,
        )

    def checkpoint(self, name):
        before = self.state()
        save = self.cold(name)
        assert self.state() == before
        self.steps.append({"save": save, "estado": before, "entrada": len(self.inputs)})
        self.capture(name + "-continue")
        self.write()

    def write(self):
        (self.output / "resultado.json").write_text(
            json.dumps(
                dict(**self.meta, etapas=self.steps, controles=self.inputs), ensure_ascii=False, indent=1
            )
            + "\n"
        )

    def chat(self):
        for _ in range(65):
            if self.unlocked():
                return
            self.press(A, wait=72)
        raise AssertionError(("diálogo", self.location(), self.position()))

    def heal(self):
        self.locate((3, 1), (7, 4))
        self.press(UP, 1, 18)
        self.press(A, wait=70)
        self.chat()
        assert all(m["ps"] == m["maximo"] for m in roster(self.c))

    def fight(self, name, *, move_selector=choose):
        initial = self.state()
        report = {"duelo": name, "estado_inicial": initial, "equipe": roster(self.c), "ataques": []}
        self.steps.append(report)
        trainer = None
        for turn in range(1200):
            callback = self.c.read32(MAIN)
            if callback == BATTLE:
                handler = self.c.read32(0x030024FC)
                if trainer is None and handler == BATTLE_MENU:
                    trainer = self.c.read16(0x0200081A)
                    report.update(treinador=trainer, adversarios=roster(self.c, True))
                    print(
                        name,
                        trainer,
                        [(m["especie"], m["nivel"]) for m in report["adversarios"]],
                        flush=True,
                    )
                    self.capture(name + "-luta")
                if handler == MOVES_MENU:
                    slot = move_selector(self.c)
                    cursor = self.c.read8(0x02000364)
                    if slot % 2 != cursor % 2:
                        self.press(RIGHT if slot % 2 else LEFT, wait=9)
                    elif slot // 2 != cursor // 2:
                        self.press(DOWN if slot // 2 else UP, wait=9)
                    else:
                        report["ataques"].append(
                            [
                                self.c.read16(ACTIVE),
                                self.c.read16(ACTIVE + 140),
                                self.c.read16(ACTIVE + 12 + 2 * slot),
                            ]
                        )
                        self.press(A, wait=80)
                elif handler == BATTLE_MENU:
                    self.press(UP, wait=9)
                    self.press(LEFT, wait=9)
                    self.press(A, wait=26)
                else:
                    self.press(A, wait=60)
            elif trainer is not None and self.unlocked():
                report.update(
                    resultado=self.c.read8(0x02000148), estado_final=self.state(), apos=roster(self.c)
                )
                self.capture(name + "-fim")
                self.write()
                assert report["resultado"] in (1, 2), (name, report["resultado"])
                return report
            elif callback in (0x081AAF35, 0x081B3AA9):
                self.press(B, wait=40)
                if self.c.read32(MAIN) == 0x081AAF35:
                    self.press(DOWN, wait=15)
                    self.press(A, wait=35)
                    self.press(A, wait=80)
            else:
                self.press(A, wait=70)
            if not trainer and turn > 85:
                break
        raise AssertionError((name, hex(callback), trainer, turn, self.position()))

    def port(self, index):
        _name, packed, actor, point, _ = SITES[index]
        start = self.state()
        mask = start["portos"] & 15 if start["portos"] & 0xFFF0 == PORT_TAG else 0
        assert not mask & (1 << index)
        self.heal()
        self.locate(divmod(packed, 256), point)
        delta = tuple(x - y for x, y in zip(actor, point))
        self.press({(-1, 0): LEFT, (1, 0): RIGHT, (0, -1): UP}[delta], 1, 18)
        self.press(A, wait=60)
        label = f"porto-{mask.bit_count() + 1}-{index}"
        report = self.fight(label)
        assert report["resultado"] == 1
        hero, stage = divmod(report["treinador"] - 1300, 4)
        assert 0 <= hero < 4 and stage == mask.bit_count()
        # JourneyTrainerSpecies scales Leaf's evolutions back down to the
        # species available at the opponent's campaign level.
        assert HERO_TEAMS[hero][0] == "Leaf"
        for m, species in zip(report["adversarios"], HERO_TEAMS[hero][1][stage], strict=True):
            if species == 5 and m["nivel"] < 16:
                species = 4
            if species == 44 and m["nivel"] < 21:
                species = 43
            assert m["especie"] == species, (m, species)
        current = self.state()
        assert current["portos"] == PORT_TAG | mask | (1 << index)
        for k in ("insignias", "viajantes", "porygon", "reencontros", "protagonista"):
            assert current[k] == start[k]
        self.checkpoint(label)

    def reunion(self, index):
        _, packed, _, point, minimum, slot, _, _ = STOPS[index]
        self.heal()
        self.locate(divmod(packed, 256), point)
        start = self.state()
        wins = start["reencontros"]
        assert self.badges() >= minimum and not wins & (1 << index)
        self.press((RIGHT, DOWN, LEFT)[index], 1, 18)
        self.press(A, wait=60)
        name = f"reencontro-{index}"
        report = self.fight(name)
        hero, stage = divmod(report["treinador"] - FIRST_TRAINER, 3)
        assert 0 <= hero < 4 and stage == (2 if slot == 2 else int(bool(wins & 5)))
        assert len(report["adversarios"]) == len(TEAMS[hero][1][stage])
        end = self.state()
        for k in ("insignias", "viajantes", "portos", "porygon", "protagonista"):
            assert end[k] == start[k]
        expected = (0x6D60 | wins | (1 << index)) if report["resultado"] == 1 else wins
        assert end["reencontros"] == expected
        self.checkpoint(name)

    def door(self, index, blocked):
        gym = GYMS[index]
        x, y = gym["entrance"]
        start = divmod(gym["city_id"], 256)
        lab = index == 23
        self.locate(start, (x - 1, y) if lab else (x, y + 1))
        for _ in range(3):
            self.walk(RIGHT if lab else UP)
            if self.location() != start or not self.unlocked():
                break
        if blocked:
            assert self.location() == start and not self.unlocked()
            assert self.c.read8(0x0203B4A8) == 0xA2, hex(self.c.read8(0x0203B4A8))
            self.capture(f"ginasio-{index}-bloqueado")
            self.chat()
        else:
            assert self.location() == divmod(gym["room_id"], 256), (self.location(), self.position())
            self.capture(f"ginasio-{index}-aberto")

    def teach(self, item, move):
        if item == 594 and not CounterTest(self).quantity(item):
            self.locate((24, 61), (4, 5))
            assert not self.flag(0x44A)
            self.press(UP, 1, 18)
            self.press(A, wait=140)
            self.capture("navio-tm13")
            self.chat()
            assert self.flag(0x44A)
        before = roster(self.c)[0]["golpes"]
        bag = CounterTest(self)
        bag.open_bag()
        for _ in range(5):
            if self.c.read8(BAG + 5) == 2:
                break
            bag.key(RIGHT)
        assert self.c.read8(BAG + 5) == 2
        target = next(i for i, (number, count) in enumerate(bag.slots(2)) if number == item and count)
        delta = target - self.c.read16(BAG + 12) - self.c.read16(BAG + 22)
        bag.key(DOWN if delta >= 0 else UP, abs(delta))
        self.capture(f"tm-{item}")
        for _ in range(10):
            self.press(A, wait=72)
        self.capture(f"escolha-do-golpe-{item}")
        self.press(DOWN, wait=35)
        for _ in range(8):
            self.press(A, wait=72)
        bag.close()
        before[1] = move
        assert roster(self.c)[0]["golpes"] == before, roster(self.c)[0]
        self.steps.append({"item": item, "aprendeu": roster(self.c)[0]})

    def gym(self, index):
        self.heal()
        self.door(index, False)
        room = self.location()
        old = self.badges()
        for attempt in range(1, 6):
            self.locate(room, LEADERS[index])
            self.press(UP, 1, 28)
            self.press(A, wait=60)
            r = self.fight(f"lider-{index}-{attempt}")
            if r["resultado"] == 1:
                break
            assert self.badges() == old and self.state()["portos"] == r["estado_inicial"]["portos"]
            self.checkpoint(f"derrota-{index}-{attempt}")
            self.heal()
            if index == 19 and attempt == 1:
                self.teach(620, 317)
            if index == 23 and attempt == 1:
                self.teach(594, 58)
        assert r["resultado"] == 1
        assert r["treinador"] == GYMS[index]["leader"]
        assert self.badges() == old + 1 and self.flag(0x1040 + index - 16)
        self.checkpoint(f"insignia-{old + 1}")

    def traveler(self, bit, button, point=None):
        if point:
            self.locate(point[:2], point[2:])
        old = self.var(0x40FF)
        assert not old & (1 << bit)
        start = self.location()
        for _ in range(4):
            self.walk(button)
            if self.location() != start:
                break
        assert self.location() != start
        if bit == 10:
            for _ in range(4):
                if not self.unlocked():
                    break
                self.walk(DOWN)
        report = self.fight(f"viajante-{bit}")
        assert report["resultado"] == 1
        assert self.var(0x40FF) == old | (1 << bit)
        self.checkpoint(f"viajante-{bit}")


def play(g, scenario, reverse):
    if scenario == "inicio":
        g.traveler(3, DOWN)
        g.gym(19 if reverse else 16)
        g.door(20, True)
        g.port(0 if reverse else 1)
        g.gym(20)
        g.heal()
        g.traveler(7, RIGHT, (37, 32, 23, 9))
        for i in [22, 21, 16] if reverse else [19, 21, 22]:
            g.gym(i)
        g.door(23, True)
        g.port(3 if reverse else 2)
        g.gym(23)
        g.heal()
        g.traveler(10, DOWN, (24, 55, 9, 10))
    elif scenario == "meio":
        g.traveler(2, UP)
        for i in [3, 2] if reverse else [0, 1]:
            g.port(i)
        g.gym(22 if reverse else 21)
        g.door(19, True)
        g.port(1 if reverse else 3)
        g.gym(19)
        g.heal()
        g.traveler(13, DOWN, (73, 0, 3, 6))
        for i in [21, 23] if reverse else [22, 23]:
            g.gym(i)
        g.door(20, True)
        g.port(0 if reverse else 2)
        g.gym(20)
    elif scenario == "final":
        g.traveler(12, DOWN)
    elif scenario in ("kanto", "hoenn", "solo", "red"):
        for i in range(3):
            g.reunion(i)
    elif scenario == "pos":
        g.locate((15, 2), (9, 4))
        g.interact("up", 1)
        for i in (3, 1, 0, 2):
            g.port(i)
        g.locate((83, 11), (13, 17))
        g.interact("up", 2)
        g.checkpoint("porygon")


def main():
    if not __debug__:
        raise RuntimeError("Execute sem -O para manter as verificações em jogo.")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=("Hard", "Normal"))
    p.add_argument("scenario", choices=SEEDS)
    p.add_argument("rom", type=Path)
    p.add_argument("bridge", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--reverse", action="store_true")
    a = p.parse_args()
    sha = digest(a.rom.read_bytes())
    assert (
        sha
        == json.loads((MOD / "gen1-4-rival-team-fix/validation.json").read_bytes())[a.edition]["campanha"][
            "output_sha256"
        ]
    )
    c = ctypes.CDLL(str(a.bridge.resolve()))
    c.read32.restype = ctypes.c_uint32
    c.image.restype = ctypes.c_void_p
    seed = (HERE.parent / SEEDS[a.scenario]).resolve()
    a.output.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory() as tmp:
        g = Campaign(c, a.rom.resolve(), seed, Path(tmp), FIELD)
        try:
            g.inputs = []
            g.steps = []
            g.output = a.output
            g.meta = {
                "edicao": a.edition,
                "cenario": a.scenario,
                "inversa": a.reverse,
                "rom_sha256": sha,
                "bateria": str(seed.relative_to(ROOT)),
                "bateria_sha256": digest(seed.read_bytes()),
            }
            g.fast_text()
            if a.scenario == "solo":
                # Separate experimental arm, never applied to a campaign run.
                # JourneyWildMean scans all six slots, including those beyond the count.
                original = roster(c)
                assert len(original) == 6 and original[0]["especie"] == 260
                for offset in range(100, 600):
                    c.write8(PARTY + offset, 0)
                c.write8(0x020365C4, 1)
                assert roster(c) == original[:1]
                g.meta["controle_sem_reservas"] = original
            g.capture("partida")
            play(g, a.scenario, a.reverse)
            g.write()
        except Exception:
            g.photo("falha")
            g.write()
            raise
        finally:
            c.stop()


if __name__ == "__main__":
    main()
