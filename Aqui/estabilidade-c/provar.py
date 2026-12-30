"""Regressão da Galactic com baterias antigas, botões e reinícios do mGBA."""
import argparse
import ctypes
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = HERE.parent / "provas-ia2-gen1-4/crise-sootopolis"
sys.path.insert(0, str(SOURCE))
from galactic import Finale
from recrutas import HALL, SHIP, SITES, count, enter
from seguir import DOWN, FIELD, RIGHT, UP, CounterTest, digest
from jornada import PARTY, roster
from percorrer import MENU


class Campaign(Finale):
    def prizes(self):
        bag = CounterTest(self)
        return [bag.quantity(i) for i in (401, 402, 403, 792, 794, 793)]

    def snapshot(self):
        assert self.unlocked()
        bag = CounterTest(self)
        pockets = [[pair for pair in bag.slots(i) if pair[0]] for i in range(5)]
        party = bytes(self.c.read8(PARTY + offset) for offset in range(100 * len(roster(self.c))))
        return dict(**self.state(), mapa=self.location(), xy=self.position(),
                    equipe_sha256=digest(party), bolsos=pockets, premios=self.prizes(),
                    recrutas=[i for i in range(1570, 1588) if self.flag(0x500 + i)],
                    guarda=self.flag(0x500 + 1588), seletiva=self.flag(0x1050),
                    galactic=self.var(0x40FE), titas=self.var(0x409B), resgate=self.var(0x40E5))

    def cycle(self, name):
        self.capture(name + "-antes")
        before = self.snapshot()
        saved = self.cold(name)  # SAVE pelo menu, exporta a Flash, encerra o core e dá Continue.
        self.press(0, 120, 0)
        after = self.snapshot()
        assert before == after, (name, [key for key in before if before[key] != after[key]])
        self.steps.append(dict(save=saved, antes=before, depois=after, entrada=len(self.inputs)))
        self.capture(name + "-continue")
        self.write()

    def control(self, report):
        # A primeira tela do campo pode ainda estar em transição. Exigir resposta ao START e B.
        self.press(0, 80, 0)
        assert self.unlocked()
        point = self.location(), self.position()
        self.press(8, wait=90)
        assert self.c.read8(MENU["sLockFieldControls"]) and self.c.read8(MENU["sNumStartMenuActions"])
        self.press(2, wait=90)
        assert self.unlocked() and point == (self.location(), self.position())
        report["controle"] = dict(mapa=point[0], xy=point[1], entrada=len(self.inputs))

    def grunt(self, i, loss=False):
        num, x, y, key = SITES[i]
        loc = HALL if num == 21 else (24, num)
        count(self, i)
        self.challenge(loc, (x, y), key)
        report = self.fight("derrota" if loss else f"recruta-{1570 + i}")
        assert report["treinador"] == 1570 + i and report["resultado"] == (2 if loss else 1)
        self.control(report)
        assert (self.location(), self.position()) == (((3, 1), (7, 4)) if loss else (loc, (x, y)))
        count(self, i if loss else i + 1)

    def approach(self, name):
        assert self.location() == HALL and self.position() == (15, 34)
        self.path((UP, 23))
        assert self.position() == (15, 11) and self.actors()["1"] == [15, 10]
        self.capture(name)
        self.press(UP, 1, 18)
        self.press(1, wait=145)
        assert not self.unlocked()
        self.capture(name + "-fala")

    def leave(self):
        self.path((DOWN, 24))
        self.walk(DOWN)
        self.press(0, 180, 0)
        assert self.unlocked() and self.location() == SHIP and self.position() == (36, 3)

    def return_to_cells(self):
        assert self.location() == SHIP and self.position() == (36, 3)
        self.press(RIGHT, 1, 18)
        self.press(1, wait=115)
        self.chat()
        assert self.location() == HALL and self.position() == (15, 34)

    def completed(self, name):
        before = self.snapshot()
        assert before["galactic"] == 7 and set(self.actors()) == {"255"}
        self.press(1, wait=100)
        assert self.snapshot() == before
        self.capture(name)


def play(g):
    count(g, 0)
    assert g.prizes() == [0] * 6
    g.approach("faltam-18")
    g.chat()
    count(g, 0)
    # Apenas nesta cópia, antes do desafio, deixar o segundo membro com 1 PS.
    for i in range(6):
        g.c.write16(PARTY + i * 100 + 86, int(i == 1))
    g.grunt(0, loss=True)
    assert all(mon["ps"] == mon["maximo"] for mon in roster(g.c))
    g.step(DOWN)
    g.cycle("centro")
    for i in range(18):
        if i and i % 3 == 0:
            g.heal()
        if i in (10, 14, 17):
            enter(g)
        if i == 10:
            g.cycle("dez")
        if i == 17:
            g.approach("falta-1")
            g.chat()
            count(g, 17)
            g.leave()
            g.cycle("pausa")
            g.return_to_cells()
            count(g, 17)
            g.capture("retomada")
        g.grunt(i)

    g.heal()
    enter(g)
    g.cycle("dezoito")
    count(g, 18)
    g.approach("liberado")
    g.rounds, g.stages = [], [0]
    report = g.fight("galactic")
    report.update(rodadas=g.rounds, etapas=g.stages)
    g.stages = g.rounds = None
    g.control(report)
    assert report["etapas"] == list(range(8)) and g.prizes() == [1, 1, 1, 0, 0, 0]
    g.cycle("premios")
    g.completed("apos-continue")
    g.leave()
    g.return_to_cells()
    g.path((UP, 23))
    g.completed("revisita")


def record(lib, ed, rom, output, source, name):
    folder = output / name
    folder.mkdir(parents=True)
    with TemporaryDirectory() as tmp:
        seed = Path(tmp) / "inicio.sav"
        with ZipFile(SOURCE / source / f"{ed}.zip") as z:
            seed.write_bytes(z.read(f"A/{name}.sav"))
        game = Campaign(lib, rom, seed, Path(tmp), FIELD)
        game.output, game.inputs, game.steps = folder, [], []
        game.meta = dict(edicao=ed, rom=digest(rom.read_bytes()), origem=digest(seed.read_bytes()))
        try:
            game.fast_text()
            game.meta["inicio"] = game.snapshot()
            game.capture("antigo")
            if name == "prisao":
                play(game)
            else:
                assert game.prizes() == [0, 0, 0, 1, 1, 1]
                game.completed("revisita")
            game.meta["fim"] = game.snapshot()
        except Exception:
            game.photo("interrupcao")
            raise
        finally:
            game.write()
            lib.stop()


def main():
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edicao", choices=("Normal", "Hard"))
    p.add_argument("ponte", type=Path)
    p.add_argument("saida", type=Path, help="Diretório novo por execução")
    p.add_argument("--roms", type=Path, default=ROOT / "roms")
    a = p.parse_args()
    lib = ctypes.CDLL(str(a.ponte.resolve()))
    lib.read32.restype = ctypes.c_uint32
    lib.image.restype = ctypes.c_void_p
    rom = (a.roms / f"Pokemon-Journey-Gen1-4-{a.edicao}.gba").resolve(strict=True)
    output = a.saida.resolve() / a.edicao
    output.mkdir(parents=True)
    record(lib, a.edicao, rom, output, "galactic", "galactic")
    record(lib, a.edicao, rom, output, "seletiva", "prisao")
    from test_gen1_4_estabilidade_c import verify
    with ZipFile(output.with_suffix(".zip"), "x", ZIP_DEFLATED) as z:
        for path in sorted(output.glob("*/*")):
            z.write(path, path.relative_to(output))
    with ZipFile(output.with_suffix(".zip")) as z:
        verify(z.read, a.edicao, digest(rom.read_bytes()))


if __name__ == "__main__":
    main()
