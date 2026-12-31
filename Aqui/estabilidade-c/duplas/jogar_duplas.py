"""Reproduz a passagem indevida e joga novamente as duplas depois de perder."""
import argparse
import ctypes
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from provar import Campaign, DOWN, FIELD, HALL, PARTY, SHIP, UP, digest, roster
from jornada import ACTIVE, choose


class Advanced(Exception):
    """A versão anterior já abriu a próxima batalha após perder."""


class Duplas(Campaign):
    def capture(self, name):
        if name in ("eren", "luffy", "cyrus", "giratina"):
            name = self.attempt + "-" + name
        super().capture(name)

    def start_round(self, entry):
        super().start_round(entry)
        if self.attempt != "desafio":
            return
        if self.before and entry["etapa"] == self.target + 1:
            raise Advanced
        if entry["etapa"] != self.target:
            return
        # Apenas na cópia de derrota, depois de formadas as duas equipes.
        for side in (0, 2):
            party = PARTY + 600 * side
            active = ACTIVE + 140 * side
            assert self.c.read16(party + 88) == self.c.read16(active + 46) > 0
            for i in range(6):
                if self.c.read16(party + 100 * i + 88):
                    self.c.write16(party + 100 * i + 86, int(i == 0))
            self.c.write16(active + 42, 1)
            self.c.write32(active + 80, 8)  # veneno
            self.c.write32(party + 80, 8)

    def battle(self, name):
        self.attempt = name
        self.rounds, self.stages = [], [self.var(0x40FE)]

        def move(core):
            if (name == "desafio" and self.var(0x40FE) == self.target
                    and core.read16(ACTIVE) == 260 and core.read8(ACTIVE + 37)):
                return 0
            return choose(core)

        try:
            report = self.fight(name, move_selector=move)
        except Advanced:
            assert self.before and self.rounds[-2]["resultado"] == 2
            return
        finally:
            event = next(s for s in self.steps if s.get("duelo") == name)
            event.update(rodadas=self.rounds, etapas=self.stages)
            self.stages = self.rounds = None
        assert not self.before
        self.control(report)
        return report

    def play(self):
        self.approach("inicio")
        report = self.battle("desafio")
        if self.before:
            return
        assert report["resultado"] == 2 and self.var(0x40FE) == self.target
        assert self.location() == HALL and self.position() == (15, 34)
        assert self.prizes() == [0] * 6
        assert all(p["ps"] == p["maximo"] for p in roster(self.c))
        self.cycle("retorno")
        self.step(DOWN)
        self.walk(DOWN)
        self.press(0, 180, 0)
        assert self.unlocked() and self.location() == SHIP and self.position() == (36, 3)
        self.cycle("navio")
        self.return_to_cells()
        self.approach("retomada")
        self.meta["personagens"] = self.actors()
        expected = {"1", "3", "4", "8", "9", "10", "255"}
        expected |= {"6"} if self.target else {"2", "5"}
        assert set(self.actors()) == expected, self.actors()
        retry = self.battle("revanche")
        assert retry["etapas"] == list(range(self.target, 8))
        assert all(r["resultado"] == 1 for r in retry["rodadas"])
        assert self.prizes() == [1, 1, 1, 0, 0, 0]
        self.cycle("premios")
        self.completed("apos-continue")
        self.leave()
        self.return_to_cells()
        self.path((UP, 23))
        self.completed("revisita")
        self.meta["fim"] = self.snapshot()


def record(lib, ed, rom, folder, target, before):
    folder.mkdir(parents=True)
    with TemporaryDirectory() as tmp:
        seed = Path(tmp) / "inicio.sav"
        with ZipFile(HERE.parent / f"{ed}.zip") as z:
            seed.write_bytes(z.read("prisao/dezoito.sav"))
        g = Duplas(lib, rom, seed, Path(tmp), FIELD)
        g.output, g.inputs, g.steps = folder, [], []
        g.target, g.before = target, before
        g.meta = dict(edicao=ed, rom=digest(rom.read_bytes()), origem=digest(seed.read_bytes()), alvo=target)
        try:
            g.fast_text()
            g.meta["inicio"] = g.snapshot()
            g.play()
        except Exception:
            g.photo("interrupcao")
            raise
        finally:
            g.write()
            lib.stop()


def compare_hall(lib, ed, original, updated, output):
    # Mesmo Continue de fase 1 e mesma aproximação da câmera nas duas ROMs.
    source = (output / "depois/luffy/navio.sav").read_bytes()
    for stage, root in (("antes", original), ("depois", updated)):
        rom = (root / f"Pokemon-Journey-Gen1-4-{ed}.gba").resolve(strict=True)
        folder = output / stage / "sala"
        folder.mkdir()
        with TemporaryDirectory() as tmp:
            seed = Path(tmp) / "navio.sav"
            seed.write_bytes(source)
            g = Campaign(lib, rom, seed, Path(tmp), FIELD)
            g.output, g.inputs, g.steps = folder, [], []
            g.meta = dict(edicao=ed, rom=digest(rom.read_bytes()), origem=digest(source))
            try:
                g.fast_text()
                assert g.var(0x40FE) == 1
                g.return_to_cells()
                g.path((UP, 23))
                assert g.position() == (15, 11)
                g.capture("sala")
                assert set(g.actors()) & {"2", "5"} == ({"2", "5"} if stage == "antes" else set())
                g.write()
            finally:
                lib.stop()


def main():
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edicao", choices=("Normal", "Hard"))
    for name in ("ponte", "antes", "depois", "saida"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    lib = ctypes.CDLL(str(a.ponte.resolve()))
    lib.read32.restype = ctypes.c_uint32
    lib.image.restype = ctypes.c_void_p
    output = a.saida.resolve() / a.edicao
    output.mkdir(parents=True)
    for stage, root in (("antes", a.antes), ("depois", a.depois)):
        rom = (root / f"Pokemon-Journey-Gen1-4-{a.edicao}.gba").resolve(strict=True)
        for target, partner in enumerate(("eren", "luffy")):
            record(lib, a.edicao, rom, output / stage / partner, target, stage == "antes")
    compare_hall(lib, a.edicao, a.antes, a.depois, output)
    with ZipFile(output.with_suffix(".zip"), "x", ZIP_DEFLATED) as z:
        for path in sorted(output.glob("*/*/*")):
            z.write(path, path.relative_to(output))


if __name__ == "__main__":
    main()
