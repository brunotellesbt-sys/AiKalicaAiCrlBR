"""Travessia pela entrada da foto. Só preparar a posição inicial no save de teste."""

from pathlib import Path
import sys, json
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "habitats-234"))
from divisas_248 import Trip, bridge, game, Run, FIELD, KEYS, digest

sys.path.insert(0, str(HERE.parents[2] / "tools/hoenn"))
from validate_atlas_approved_routes import capture_atlas

C, M, V = 0x2506, 0x6009, 0x2505
CROSS = {
    (C, 46, 39, "D"): (M, 14, 0),
    (M, 14, 0, "U"): (C, 46, 39),
    (M, 51, 60, "R"): (V, 0, 20),
    (V, 0, 20, "L"): (M, 51, 60),
}
LAND = {
    (M, 22, 20, "D"),
    (V, 8, 20, "L"),
    (M, 19, 26, "L"),
    (M, 16, 43, "R"),
    (M, 38, 60, "R"),
}


class Cruise(Trip):
    def ferry(self):
        def keys(seq):
            for k in seq:
                self.g.press(
                    {"A": 1, "B": 2, "U": 64, "D": 128}[k], 2, 110 if k in "AB" else 35
                )

        def voyage(target, name):
            keys("AA")
            assert self.c.read32(0x030067D8) == 0x0820F501
            self.shot("balsa-" + name)
            self.c.frames(650, 0)
            assert self.state() == (target, 16, 13, 1) and self.g.unlocked(), (
                self.state()
            )
            self.record(name)
            keys("U")

        # Falar com o marinheiro. Sair sem viajar e reabrir o menu.
        keys("AA")
        self.record("barqueiro")
        keys("B")
        assert self.g.unlocked()
        self.resume("continue-casa")
        self.g.press(16, 2, 35)
        self.ports = []
        for name, choices, mid in [
            ("pallet", "ADD", 0x4C29),
            ("dewford", "DAAD", 0x4C3B),
            ("two-island", "DDAD", 0x4C33),
        ]:
            keys("AA" + choices)
            self.shot("menu-" + name)
            voyage(mid, name)
            keys("AAAUU")
            self.shot("menu-volta-" + name)
            voyage(0x600A, "celadon-" + name)
            self.ports.append([mid, self.state()[0]])

    def cabin(self):
        self.walk("R" * 8)
        self.record("fachada")
        self.g.press(64, 16, 270)
        assert self.state() == (0x600A, 11, 14, 1), self.state()
        self.walk("UURRRR")
        self.g.press(16, 2, 22)
        self.ferry()
        self.walk("LLLL")
        self.g.press(128, 36, 290)
        self.record("saida")
        assert self.state() == (M, 22, 15, 1), self.state()
        self.g.press(64, 16, 270)
        assert self.state() == (0x600A, 11, 14, 1)
        self.walk("U")
        self.g.press(128, 36, 290)
        assert self.state() == (M, 22, 15, 1)
        self.walk("R" * 6)
        self.reef("D", "areia-leste")
        self.walk("L" * 10)
        self.reef("D", "areia-oeste")
        self.walk("R" * 4)
        self.record("farol")

    def sides(self):
        self.walk("RRRRUU")
        self.reef("L", "lateral-farol")
        self.walk("U")
        self.reef("L", "topo-farol")
        self.walk("U")
        self.reef("L", "lateral-pedra")
        self.walk("U")
        self.reef("L", "topo-pedra")
        self.walk("DDDDDLLLLLLLLU")
        self.reef("R", "lateral-barco")
        self.walk("U")
        self.reef("R", "topo-barco")
        self.walk("DDRRRR")
        assert self.state() == (M, 22, 21, 8)

    def reef(self, direction, label):
        before = self.state()
        self.g.press(KEYS[direction][0], 32, 40)
        assert self.state() == before and self.g.unlocked()
        self.record(label)

    def chart(self, name):
        sym = dict(
            gMain=0x030067D4,
            sNumStartMenuActions=0x0203AEAE,
            sCurrentStartMenuActions=0x0203AEA0,
            sStartMenuItems=0x09091950,
            StartMenuWorldMapCallback=0x0821E0E8,
            sStartMenuCursorPos=0x0203AE9C,
            CB2_JourneyWorldMap=0x0817AAC4,
            sJourneyWorldMap=0x02009A78,
        )

        def capture(tag):
            ptr = self.c.read32(sym["sJourneyWorldMap"])
            v = [self.c.read8(ptr + i) for i in range(2060, 2065)]
            print(name, tag, v, flush=True)
            self.charts[name + "-" + tag] = v
            assert (
                v[:2]
                == dict(
                    norte=[65, 33], centro=[65, 37], curva=[65, 39], leste=[71, 39]
                )[name]
            ), v
            self.shot(name + "-" + tag)

        capture_atlas(
            dict(
                lib=self.c,
                s=sym,
                press=lambda k: self.g.press(k, 2, 40),
                step=lambda n: self.c.frames(n, 0),
                picture=capture,
            )
        )
        self.g.press(2, wait=200)
        self.g.press(2, wait=90)
        assert self.g.unlocked()

    def walk(self, steps):
        for key in steps:
            pos = (*self.state()[:3], key)
            if pos in LAND:
                assert self.state()[3] == 1
                self.g.press(KEYS[key][0], 20, 40)
                assert self.state()[3] == 1 and self.g.unlocked()
                self.g.press(1, 2, 75)
                for _ in range(30):
                    if self.g.unlocked():
                        break
                    self.g.press(1, wait=55)
                self.c.frames(120, 0)
                mid, x, y, _ = pos
                _, dx, dy = KEYS[key]
                assert self.state() == (mid, x + dx, y + dy, 8), (pos, self.state())
                self.track.append([key, *self.state()])
            else:
                self.move(key, border=CROSS.get(pos))

    def record(self, name):
        self.shot(name)
        print(name, self.state(), flush=True)

    def resume(self, name):
        old = self.state()
        self.saves[name] = self.svc.save_and_continue(self.dest / (name + ".sav"))
        assert old == self.state() and self.g.unlocked(), (old, self.state())
        self.record(name)

    def trip(self):
        c = self.c
        t = c.read32(0x030052D0) + 30
        c.write8(t, (c.read8(t) & ~7) | 2)
        self.g.warp((37, 6), 46, 36)
        c.frames(120, 0)
        assert self.state() == (C, 46, 36, 1)
        self.repel(250)
        self.saves = {}
        self.charts = {}
        self.record("foto")
        self.walk("DDDD")
        self.record("entrada")
        self.walk("DDRRR")
        self.g.press(16, 2, 22)
        self.g.press(1, wait=120)
        assert not self.g.unlocked()
        self.record("placa")
        self.g.press(2, wait=60)
        self.walk("LLL" + "D" * 13)
        self.record("cais")
        self.cabin()
        self.walk("D" * 5)
        self.resume("continue-tablado")
        self.chart("norte")
        self.walk("D")
        self.record("surf")
        self.sides()
        self.walk("L" * 8 + "D" * 5 + "R" * 4)
        self.record("praia1")
        self.walk("R")
        assert self.state() == (M, 19, 26, 1)
        self.walk("L")
        self.walk("D" * 17)
        self.record("praia2")
        self.chart("centro")
        self.walk("LL")
        assert self.state() == (M, 16, 43, 1)
        self.walk("RR")
        self.walk("D" * 9)
        self.record("curva")
        self.chart("curva")
        self.resume("continue-canal")
        self.walk("D" * 5 + "R" * 24)
        self.record("leste")
        self.chart("leste")
        self.walk("LLDDDLL")
        assert self.state() == (M, 38, 60, 1)
        self.walk("RRUUURRRDDD")
        self.walk("R" * 9)
        self.record("oeste")
        self.walk("UUUU")
        self.reef("U", "recife-norte")
        self.walk("D" * 9)
        self.reef("D", "recife-sul")
        self.walk("U" * 5)
        self.walk("R" * 8)
        self.record("vermilion")
        assert self.state() == (V, 8, 20, 1)
        self.resume("continue-vermilion")
        self.walk(
            "L" * 17
            + "U" * 3
            + "L" * 25
            + "U" * 31
            + "L" * 4
            + "U" * 5
            + "R" * 8
            + "U" * 6
            + "L" * 8
            + "U" * 19
        )
        assert self.state() == (C, 46, 36, 1)
        self.record("volta")
        assert len(self.duels) == 4
        self.resume("continue-celadon")
        assert [d["treinador"] for d in self.duels] == [173, 462, 1448, 1446]


def main():
    c = bridge(Path(sys.argv[1]))
    ed = sys.argv[2]
    dest = Path(sys.argv[3]) / ed
    dest.mkdir(parents=True, exist_ok=True)
    rom, save = game(ed)
    with TemporaryDirectory() as tmp:
        g = Run(c, rom, save, Path(tmp), FIELD)
        t = Cruise(g, dest)
        try:
            t.trip()
            log = dict(
                rom=digest(rom.read_bytes()),
                base=digest(save.read_bytes()),
                passos=t.track,
                duelos=t.duels,
                saves=t.saves,
                telas=t.frames,
                atlas=t.charts,
                balsas=t.ports,
            )
            (dest / "viagem.json").write_text(
                json.dumps(log, separators=(",", ":")) + "\n"
            )
        except Exception:
            print(t.state(), t.track[-2:], flush=True)
            t.shot("erro")
            raise
        finally:
            c.stop()


if __name__ == "__main__":
    main()
