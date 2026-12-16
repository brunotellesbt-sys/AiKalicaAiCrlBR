"""Controller tour of the private estuary. Read-only observation after Continue."""

import ctypes
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from costa import Coast, REVERSE, RIVER, ROUTES, routes
from ligacao import ARCHIVE
from travessias import Campaign, FIELD, Voyage, badges, bridge, digest, members, PARTY
from water_path_saves import slots

OLD = HERE.parents[3] / "provas-ia2-gen1-4/fallarbor-234/rota114/campo.zip"
PREVIOUS = "e0bdc7da9eaf1d5cb41b92efcfef9e5fa515b051f63b2c5779e9c67f6ea3fa96"


def battery(ed, case):
    early = case in ("sem", "com")
    archive, expected = (HERE.parent / "provas.zip", ARCHIVE) if early else (OLD, PREVIOUS)
    assert digest(archive.read_bytes()) == expected
    with ZipFile(archive) as z:
        return z.read(f"{ed}/{case}/rio.sav" if early else f"{ed}/{case}.sav")


class Crossing(Voyage):
    def crossing(self, label):
        for frame in (9, 12, 15, 18):
            self.c.frames(3, 0)
            self.snap(f"{label}-quadro-{frame:02d}")
        self.c.frames(21, 0)

    def escape(self, label, start, key, border):
        # The field callback can return during the fade. Do not send the
        # next direction before the avatar is visible and accepts input.
        super().escape(label, start, key, border)
        self.press(0, 1, 95)
        self.snap(label + "-retomada")

        if self.pos() == start:
            # Turning in Surf can trigger an encounter before moving.
            # Require the same original word and avatar. Reissue the one
            # missing input, then let Voyage assert the actual destination.
            self.observe(start)
            self.press(key, 1, 5)
            if border and self.pos() != start:
                self.crossing(label)
            else:
                self.c.frames(33, 0)

    def travel(self, path):
        for d in path:
            super().travel(d)
            n = len(self.steps)
            # Inspect both sides and the elbows of the turn before entering 115.
            if n in (1, 30, 40, 42, 45, 46, 48, 75, 76):
                self.press(0, 1, 149)
                self.observe(self.pos())
                self.chart(f"curva-{n}")
            if n in (40, 75):
                self.resume(f"canal-{n}")


def check(core, rom, seed, case, out):
    out.mkdir(parents=True)
    flags = [0] * 3 if case in ("sem", "com") else [255] * 3
    data = rom.read_bytes()
    with TemporaryDirectory() as tmp:
        source = Path(tmp) / "seed.sav"
        source.write_bytes(seed)
        game = Crossing(core, rom, source, Path(tmp), FIELD)
        game.table, game.coast = Campaign(rom).symbols(), Coast(data)
        game.out, game.track, game.buttons, game.steps = out, [], [], []
        game.files, game.saves, game.atlas = {}, {}, {}
        try:
            game.observe(RIVER)
            assert badges(game) == flags
            group = members(core)
            game.snap("inicio")
            plan = routes(game.coast)
            for name, path in plan.items():
                game.travel(path)
                game.observe(ROUTES[name][1])
                game.chart(name)
                game.resume(name)
                game.travel("".join(REVERSE[k] for k in reversed(path)))
                game.observe(RIVER)
                game.chart("volta-" + name)
                game.resume("volta-" + name)
                assert badges(game) == flags
            last = slots(seed)[1]
            for name in game.saves:
                backup, current = slots((out / (name + ".sav")).read_bytes())
                assert backup == last
                last = current
            report = dict(
                rom=digest(data),
                seed=digest(seed),
                routes=plan,
                files=game.files,
                team=group,
                badges=flags,
                steps=game.steps,
                track=game.track,
                buttons=game.buttons,
                saves=game.saves,
                atlas=game.atlas,
            )
            (out / "viagem.json").write_text(json.dumps(report, indent=1) + "\n")
        except Exception:
            game.snap("interrupcao")
            print(
                "Stopped",
                len(game.steps),
                game.pos(),
                core.read8(0x02000148),
                core.read16(PARTY + 86),
            )
            raise
        finally:
            core.stop()


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    library, inputs, output, ed, case = sys.argv[1:]
    assert ed in ("Normal", "Hard") and case in ("sem", "com", "oeste", "volta")
    core = bridge(Path(library))
    core.read32.restype = ctypes.c_uint32
    rom = Path(inputs).resolve() / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    check(core, rom, battery(ed, case), case, Path(output) / ed / case)
