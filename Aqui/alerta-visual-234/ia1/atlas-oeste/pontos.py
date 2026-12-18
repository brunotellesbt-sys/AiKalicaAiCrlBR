"""Confirmar o ícone realmente aberto pelo menu, no mapa geral e no zoom."""

from jogar import Trip, Campaign, Coast, FIELD, bridge, digest
from travessias import AVATAR
from pathlib import Path
import ctypes, json, sys, tempfile

SAMPLES = [
    ((37, 44, 64, 10), (87, 6)),
    ((0, 19, 16, 51), (18, 96)),
    ((76, 48, 16, 13), (87, 6)),
    ((76, 49, 16, 13), (18, 96)),
    ((0, 13, 8, 12), (32, 67)),
    ((0, 29, 10, 26), (22, 70)),
    ((0, 30, 5, 35), (17, 77)),
    ((96, 6, 34, 42), (97, 35)),
    ((37, 12, 14, 10), (135, 39)),
    ((37, 13, 24, 11), (167, 41)),
    ((37, 14, 13, 20), (202, 49)),
    ((37, 15, 18, 21), (156, 67)),
    ((37, 16, 12, 7), (193, 79)),
    ((37, 17, 11, 10), (162, 102)),
    ((37, 18, 11, 12), (196, 97)),
]


class Marker(Trip):
    def observe(self, expected, mode=None):
        super().observe(expected, self.mode if mode is None else mode)


def run(lib, base, output, ed):
    c = bridge(lib)
    c.read32.restype = ctypes.c_uint32
    rom = (base / f"Pokemon-Journey-Gen1-4-{ed}.gba").resolve()
    battery = Path(f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav")
    dest = output / ed / "pontos"
    dest.mkdir(exist_ok=True, parents=True)
    coast = Coast(rom.read_bytes())
    atlas = {}
    for pos, pin in SAMPLES:
        with tempfile.TemporaryDirectory() as tmp:
            g = Marker(c, rom, battery, Path(tmp), FIELD)
            g.out, g.buttons, g.atlas, g.track, g.steps, g.coast, g.table = (
                dest,
                [],
                atlas,
                [],
                [],
                coast,
                Campaign(rom).symbols(),
            )
            g.files, g.saves = {}, {}
            try:
                try:
                    g.warp(pos[:2], *pos[2:])
                except AssertionError:
                    # Em Four Island, o diálogo automático à saída do Centro
                    # move o jogador uma casa à esquerda antes de liberar o menu.
                    if pos != (37, 15, 18, 21) or g.pos() != pos or g.unlocked():
                        raise
                    for _ in range(12):
                        if g.unlocked():
                            break
                        g.press(2, wait=68)
                    pos = (37, 15, 17, 21)
                g.mode = 8 if coast.word(pos) >> 12 == 1 else 1
                print(ed, pos, "mode", c.read8(AVATAR) & 31, hex(coast.word(pos)), flush=True)
                g.observe(pos)
                tag = "%d-%d" % pos[:2]
                g.chart(tag)
                for zoom in ["1x", "2x"]:
                    read = tuple(atlas[f"{tag}-atlas-{zoom}"][4:6])
                    print(tag, zoom, read, flush=True)
                    assert read == pin, (pos, pin, read)
            finally:
                c.stop()
    (dest / "registro.json").write_text(
        json.dumps(dict(rom=digest(rom.read_bytes()), atlas=atlas), indent=2) + "\n"
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]), sys.argv[4])
