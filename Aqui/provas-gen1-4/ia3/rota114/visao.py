"""Optional overviews using IA 2's two-camera mGBA procedure, separate from the trips."""
import ctypes
from pathlib import Path
import sys
import tempfile

from costa import Coast, NORTH, RIVER, SEA, SOUTH
sys.path.insert(0, str(Path('Aqui/provas-ia2-gen1-4/alerta-234').resolve()))
from panorama import play, panorama


def main(bridge, output, *rooms, roms=Path('roms')):
    points = [tuple(map(int, code.split("."))) for code in rooms] if rooms else (RIVER, SEA, NORTH, SOUTH)
    core = ctypes.CDLL(bridge)
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    for ed in ('Normal', 'Hard'):
        save = Path('Aqui/provas-ia2-gen1-4/24-insignias') / f'{ed.lower()}-24-insignias.sav'
        rom = roms / f'Pokemon-Journey-Gen1-4-{ed}.gba'
        coast = Coast(rom.read_bytes())
        folder = Path(output) / ed / 'mapas'
        folder.mkdir(parents=True)
        for group, number, *_ in points:
            w, h, _, _ = coast.layout(group, number)
            with tempfile.TemporaryDirectory() as tmp, play(core, rom.resolve(), save, Path(tmp)) as g:
                g.c.frames(32, 0)
                panorama(g, (group, number), w, h, save).save(folder / f'{group}-{number}.png')


if __name__ == '__main__':
    main(*sys.argv[1:])
