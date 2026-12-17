"""Baterias antigas de 24 insígnias. Controle somente nas células editadas do #264."""

import ctypes
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / "tools/hoenn"))
from gen1_4_downloads import rom_at_layer

sys.path.insert(0, str(ROOT / "Aqui/provas-ia2-gen1-4/foz"))
from jogar import (
    FIELD,
    RIVER,
    Campaign,
    Coast,
    Encounter,
    Local,
    badges,
    battery,
    bridge,
    digest,
    edited,
    members,
    route,
    slots,
)
from travessias import grid_word


class Cameras(Local):
    def observe(self, expected, mode=8):
        super().observe(expected, mode)
        g, m, x, y = expected
        header = self.coast.pointer(self.coast.pointer(0x1516C90 + 4 * g) + 4 * m)
        layout = self.c.read32(0x02001AA0)
        assert layout == 0x08000000 + self.coast.pointer(header)
        banks = [self.c.read32(layout + i) for i in (16, 20)]
        assert banks == [
            0x08000000 + self.coast.pointer(layout - 0x08000000 + i) for i in (16, 20)
        ]
        view = {}
        for k, (dx, dy) in {
            "U": (0, -1),
            "D": (0, 1),
            "L": (-1, 0),
            "R": (1, 0),
        }.items():
            other = self.coast.adjacent(expected, k)
            if edited(other) and other[:2] != (g, m):
                word = grid_word(self.c, x + dx, y + dy)
                assert word == self.coast.word(other), (expected, k, other, hex(word))
                view[k] = word
        self.views.append([layout, *banks, view])

    def crossing(self, label):
        if not self.detail:
            return super().crossing(label)
        # A volta do mar inicia a rolagem depois do quadro 18.
        # Observar o intervalo inteiro sem mudar o tempo do controle.
        for frame in range(9, 39, 3):
            self.c.frames(3, 0)
            self.snap(f"{label}-quadro-{frame:02d}")
        self.c.frames(3, 0)

    def measure(self, label):
        # Only read video memory. Let the map title finish before sampling.
        self.press(0, 1, 210)
        raw = lambda a, n: bytes(self.c.read8(a + i) for i in range(n))
        phases = {}
        for i in range(64):
            tile = raw(0x06000000 + 32 * 0x1C6, 64)
            key = digest(tile)
            if key not in phases:
                name = f"{label}-{i:02}"
                self.snap(name)
                sample = [name, tile.hex(), raw(0x05000000, 512).hex()]
                if self.detail:
                    # A espuma da margem tem animação independente.
                    sample.extend(
                        [
                            raw(0x06000000 + 32 * 0x1D2, 8 * 32).hex(),
                            raw(0x06000000 + 32 * 0x1F8, 4 * 32).hex(),
                        ]
                    )
                phases[key] = sample
            self.c.frames(2, 0)
        assert len(phases) == 8, (label, len(phases))
        self.phases[label] = phases

    def travel(self, path):
        for key in path:
            origin = self.pos()
            if not edited(origin):
                raise ValueError(origin)
            dest = self.coast.step(origin, key)
            if not edited(dest):
                raise ValueError(dest)
            border = dest[:2] != origin[:2]
            label = f"passo-{len(self.steps) + 1:03}"
            if border:
                self.measure(label + "-entrada")
            super().travel(key)
            if border:
                self.measure(label + "-saida")


def camera_copy(folder, ed):
    rom = Path(folder) / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    rom.write_bytes(rom_at_layer(ROOT, ed, "gen1-4-camera-114"))
    return rom


def run(core, ed, case, target, baseline):
    with TemporaryDirectory() as tmp:
        rom = (
            baseline / f"Pokemon-Journey-Gen1-4-{ed}.gba"
            if baseline
            else camera_copy(tmp, ed)
        )
        record(core, ed, case, target, baseline, rom)


def record(core, ed, case, target, baseline, rom):
    pack = "gen1-4-foz" if baseline else "gen1-4-camera-114"
    data = rom.read_bytes()
    manifest = json.loads((ROOT / "mods/hoenn" / pack / "manifest.json").read_bytes())
    sha = digest(data)
    if sha != manifest[ed]["rom_sha256"]:
        raise ValueError("ROM incompatível com o manifesto")
    coast = Coast(data)
    seed = battery(ed, case)
    lane = {"oeste": 3, "volta": 4}[case]
    path = route(coast, lane)
    first = (
        [1, 2, 26, 50, 70, 89, 90, 107, 121, 122, 126]
        if lane == 3
        else [2, 3, 26, 50, 70, 91, 92, 108, 124, 139, 140, 147]
    )
    assert len(path) == first[-1] * 2
    pos = RIVER
    cursor = 0
    with TemporaryDirectory() as tmp:
        save = Path(tmp) / "anterior.sav"
        for goal in first + [len(path) - v for v in reversed([0] + first[:-1])]:
            save.write_bytes(seed)
            for attempt in range(16):
                out = target / ed / case / f"{cursor:03}-{attempt:02}"
                out.mkdir(parents=True)
                game = Cameras(core, rom, save, Path(tmp), FIELD)
                game.detail = not baseline
                try:
                    game.out, game.coast, game.table = (
                        out,
                        coast,
                        Campaign(rom).symbols(),
                    )
                    game.buttons, game.steps, game.track, game.views = [], [], [], []
                    game.files, game.phases, game.saves, game.atlas = {}, {}, {}, {}
                    game.observe(pos)
                    assert badges(game) == [255] * 3
                    game.press(0, 1, 20 + 17 * attempt)
                    game.snap("inicio")
                    log = {
                        "rom": sha,
                        "seed": digest(seed),
                        "start": cursor,
                        "attempt": attempt,
                        "team": members(core),
                        "badges": badges(game),
                        "inputs": game.buttons,
                        "steps": game.steps,
                        "track": game.track,
                        "views": game.views,
                        "phases": game.phases,
                        "files": game.files,
                        "atlas": game.atlas,
                        "saves": game.saves,
                    }
                    try:
                        game.travel(path[cursor:goal])
                    except Encounter:
                        log["status"] = "encontro"
                    else:
                        pos = game.pos()
                        if goal in (len(path) // 2, len(path)):
                            assert pos == (
                                (92, 69, lane, 0) if goal == len(path) // 2 else RIVER
                            )
                        game.chart("atlas")
                        game.resume("local")
                        assert badges(game) == [255] * 3
                        new = (out / "local.sav").read_bytes()
                        assert slots(new)[0] == slots(seed)[1]
                        cursor, seed = goal, new
                        log["status"] = "salvo"
                    (out / "registro.json").write_text(json.dumps(log, indent=1) + "\n")
                    print(ed, case, cursor, attempt, log["status"], flush=True)
                    if goal == cursor:
                        break
                finally:
                    core.stop()
            else:
                raise ValueError((ed, case, cursor, "encontros"))
    assert pos == RIVER and cursor == len(path)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    lib, target, ed, case, *base = sys.argv[1:]
    core = bridge(Path(lib))
    core.read32.restype = ctypes.c_uint32
    run(core, ed, case, Path(target), Path(base[0]) if base else None)
