"""Prova do caso 06. Reabrir as duas alturas da ponta antiga, sem preparar o campo."""

import ctypes
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(HERE.parent / "rota114"), str(ROOT / "tools/hoenn")]
from travessias import (
    AVATAR,
    FIELD,
    Coast,
    Voyage,
    badges,
    bridge,
    digest,
    grid_word,
    members,
)
from gen1_4_downloads import rom_at_layer
from water_path_saves import slots

SOURCE = ROOT / "Aqui/provas-ia2-gen1-4/recuo/campo.zip"
LAYER = "gen1-4-paginas-estojo"
TIP = (5, 15)
WATER = (4, 15)
EDITED = [(x, y) for x in (4, 5) for y in range(11, 16)]


class Quay(Voyage):
    def observe(self, xy, mode):
        if xy not in EDITED or (xy[0] == 5 and xy != TIP):
            raise ValueError(xy)
        assert self.pos() == (37, 8, *xy) and self.unlocked(), (self.pos(), xy)
        assert self.var(0x40DC) == 13 and badges(self) == [255] * 3
        assert members(self.c) == self.team
        assert self.c.read8(AVATAR) & 31 == mode
        height = self.c.read8(0x0200159B) & 15
        assert height == (1 if mode == 8 else 3)
        window = [grid_word(self.c, x, y) for x, y in EDITED]
        assert window == self.words
        self.track.append([*self.pos(), mode, height, len(self.buttons), window])

    def cold(self, label, xy, mode):
        self.observe(xy, mode)
        self.snap(label + "-antes")
        path = self.out / (label + ".sav")
        self.files[path.name] = self.save_continue(path)
        previous, active = slots(path.read_bytes())
        assert previous == self.active
        self.active = active
        self.observe(xy, mode)
        self.snap(label + "-continue")
        self.saves[label] = len(self.track) - 1

    def swim(self, key, target):
        start = self.position()
        dx, dy = {16: (1, 0), 32: (-1, 0), 64: (0, -1), 128: (0, 1)}[key]
        assert target == (start[0] + dx, start[1] + dy)
        assert target in EDITED and (target[0] == 4 or target == TIP)
        for _ in range(3):
            self.press(key, 3, 44)
            if self.position() != start:
                break
        # A chamada do PokéNav pode interromper o retorno no meio da coluna.
        if not self.unlocked():
            assert self.c.read32(0x030067D8) == FIELD
            self.press(0, 1, 700)
            self.snap("pausa-" + str(len(self.track)))
            for _ in range(60):
                if self.unlocked():
                    break
                self.press(2, 1, 55)
        self.observe(target, 8)

    def route(self, tag):
        if tag == "ponta":
            self.observe(TIP, 1)
            self.snap("entrada")
            self.press(32, 20, 42)
            self.cold("madeira", TIP, 1)
            self.press(32, 20, 42)
            self.observe(TIP, 1)
            self.press(1, 1, 65)
            assert not self.unlocked() and self.position() == TIP
            self.snap("pergunta")
            for _ in range(14):
                self.press(1, 1, 55)
                if self.unlocked():
                    break
            self.press(0, 1, 150)
            self.cold("embarque", WATER, 8)
        else:
            self.observe(WATER, 8)
            self.snap("entrada")
            self.swim(16, TIP)
            self.cold("sob", TIP, 8)
            self.swim(32, WATER)
            for y in range(14, 10, -1):
                self.swim(64, (4, y))
            self.cold("norte", (4, 11), 8)
            for y in range(12, 16):
                self.swim(128, (4, y))
            self.cold("volta", WATER, 8)
        self.press(0, 1, 210)
        self.observe(WATER, 8)
        self.snap("fim")


def record(core, rom, ed, tag, old, folder):
    folder.mkdir(parents=True)
    seed = rom.parent / "origem.sav"
    seed.write_bytes(old)
    data = rom.read_bytes()
    coast = Coast(data)
    game = Quay(core, rom, seed, rom.parent, FIELD)
    try:
        game.out, game.team, game.active = folder, members(core), slots(old)[1]
        game.buttons, game.track, game.files, game.saves = [], [], {}, {}
        game.words = [coast.word((37, 8, x, y)) for x, y in EDITED]
        game.route(tag)
        report = dict(
            edition=ed,
            rom=digest(data),
            seed=digest(old),
            team=game.team,
            badges=badges(game),
            inputs=game.buttons,
            track=game.track,
            files=game.files,
            saves=game.saves,
        )
        (folder / "registro.json").write_text(json.dumps(report, indent=1) + "\n")
        print(ed, tag, len(game.track), len(game.saves), flush=True)
    finally:
        core.stop()


def run(library, out):
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    core = bridge(library)
    core.read32.restype = ctypes.c_uint32
    parent = json.loads((ROOT / "mods/hoenn" / LAYER / "manifest.json").read_bytes())
    with ZipFile(SOURCE) as z, TemporaryDirectory() as tmp:
        for ed in ("Normal", "Hard"):
            rom = Path(tmp) / (ed + ".gba")
            data = rom_at_layer(ROOT, ed, LAYER)
            assert digest(data) == parent[ed]["rom_sha256"]
            rom.write_bytes(data)
            for tag in ("ponta", "surf"):
                seed = z.read(f"{ed}/{tag}-base.sav")
                record(core, rom, ed, tag, seed, out / ed / tag)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
