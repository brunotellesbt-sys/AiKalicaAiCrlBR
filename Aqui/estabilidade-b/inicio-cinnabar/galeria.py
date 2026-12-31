"""Capturas de AREA e leitura das grades da ROM com os bancos do Porymap."""

from pathlib import Path
from struct import iter_unpack
import sys
from tempfile import TemporaryDirectory

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/stability"))
from run import Session, frame

sys.path.insert(0, str(ROOT / "Aqui/ia5-camaras-e-treino/area"))
from verificar import locations, AREA, open_area

sys.path.insert(0, str(ROOT / "tools/porymap"))
from campanha import Campaign
from mapa import terrain
from revisar_tiles import read_map


def maps(roms, out):
    games = tuple(
        Campaign((roms / f"Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes())
        for ed in ("Normal", "Hard")
    )
    game = games[0]
    for key in ((37, 8), (96, 53), (96, 110), (96, 111)):
        lid = game.lids[key]
        art = read_map(games, key, None)[1]
        w, h, grid, *_ = terrain(game.data, game.layouts[lid])
        pic = Image.new("RGB", (16 * w, 16 * h))
        for j, (word,) in enumerate(iter_unpack("<H", grid)):
            pic.paste(art.image(word & 1023), (16 * (j % w), 16 * (j // w)))
        pic.save(out / f"J{lid}.png")


def area(lib, roms, out, tag, ed):
    rom = roms / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    rows = locations(rom.read_bytes()[AREA])
    for n in (284, 325):
        with TemporaryDirectory() as tmp:
            s = Session(lib, rom, seed, Path(tmp), out / ed)
            try:
                state = open_area(s.g, n)
                assert state and s.read16(state + 4) == n
                count = s.read8(state + 38)
                sprites = [
                    0x02039D50 + 68 * s.read8(state + 6 + i) for i in range(count)
                ]
                pins = [(s.read16(a + 50), s.read16(a + 52)) for a in sprites]
                assert pins == [(x, y) for _, x, y in rows[n]]
                print(ed, tag, n, count)
                frame(s).save(out / ed / f"{tag}-{n}.png")
            finally:
                s.c.stop()


if __name__ == "__main__":
    lib, before, after, out = map(Path, sys.argv[1:])
    out.mkdir(parents=True, exist_ok=True)
    maps(after, out)
    for ed in ("Normal", "Hard"):
        area(lib, before, out, "antes", ed)
        area(lib, after, out, "depois", ed)
