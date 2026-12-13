"""Isolated mGBA camera survey. The travel proof in percurso.py never calls warp."""
import json
from pathlib import Path
import sys
import tempfile

from PIL import Image

from campanha import MOON, bridge
from percorrer import Run, digest, image, profile, symbols
from prepare_lunar_beach import WIDTH, HEIGHT


def survey(source, base, library, ed, out):
    report = json.loads((out/'percurso.json').read_bytes())
    assert report['edition'] == ed and report['elf'] == digest(source/'pokeemerald.elf')
    core = bridge(library)
    table = symbols(source)
    sheet = Image.new('RGB', (WIDTH*16, HEIGHT*16))
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        profile(source, base, ed, table, tmp)
        rom = tmp/'pokeemerald.gba'
        assert digest(rom) == report['rom']
        run = Run(core, rom, out/'praia.sav', tmp, table['CB2_Overworld'][0] | 1)

        def camera(x, y):
            run.warp(MOON, x, y)
            core.frames(174, 0)  # 210 + 174 frames, as in #207.
            return image(core)

        try:
            core.frames(32, 0)
            for y in range(0, HEIGHT, 8):
                for x in range(0, WIDTH, 12):
                    u, v = min(x+6, WIDTH-1), y+4
                    left = 112 + 16*(x-u)
                    frame = camera(u, v).crop((left, 8, left+192, 136))
                    # The same coordinates seen from three squares west, clear of the avatar.
                    second = camera(u-3, v)
                    frame.paste(second.crop((152, 48, 184, 104)), (104-left, 40))
                    sheet.paste(frame, (x*16, y*16))
        finally:
            core.stop()
    folder = out.parent/'panorama'
    folder.mkdir(exist_ok=True)
    sheet.save(folder/f'{ed}.png')


if __name__ == '__main__':
    source, base, library, ed, out = sys.argv[1:]
    survey(Path(source), Path(base), Path(library), ed, Path(out))
