"""Record case 15. A diagnostic only, not an acceptance test for #236."""
import argparse
import ctypes
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from visitas import AQUI, FIELD, Regional, digest

STAGES = ['02/2','A/inicio/insignia-6']
for order in 'AB':
    STAGES.extend(order+'/'+key for key in ('vinte/insignia-20','vinteum/reencontro-2','silph/silph'))
POINTS = [('rua',(37,10),(24,16)), ('5f',(35,51),(22,20)), ('11f',(35,57),(5,18))]


def inspect(core, ed, rom, output, path):
    tag = path.replace('/','_')
    source = (f'integracao-ia1-pos-210/provas/aberturas-{ed}.zip' if path.startswith('02')
              else f'provas-ia2-gen1-4/campanha-v11/{ed}.zip')
    with TemporaryDirectory() as temp:
        save = Path(temp)/'base.sav'
        with ZipFile(AQUI/source) as z:
            save.write_bytes(z.read(path+'.sav'))
        g = Regional(core, rom, save, save.parent, FIELD)
        g.output, g.inputs, g.steps, g.meta = output, [], [], {}
        try:
            g.fast_text()
            row = dict(name=path, rom=digest(rom), seed=digest(save),
                       badges=[a.bit_count() for a in g.progress()['insignias']],
                       flags=[g.flag(i) for i in (0x181b,0x181c,0x1984,0x1a2b)], scenes=[])
            for name, loc, xy in POINTS:
                try:
                    g.warp(loc, *xy)
                except AssertionError:
                    # Wait for slow transitions and independently recheck all postconditions.
                    core.frames(400, 0)
                core.frames(100, 0)
                assert g.location() == loc and g.position() == xy and g.unlocked()
                g.photo(tag+'-'+name)
                row['scenes'].append([name, g.actors()])
            return row
        finally:
            core.stop()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bridge')
    parser.add_argument('roms', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('edition', choices=['Normal','Hard'])
    args = parser.parse_args()
    core = ctypes.CDLL(args.bridge)
    core.read32.restype = ctypes.c_uint32
    core.image.restype = ctypes.c_void_p
    ed = args.edition
    dest = args.out/ed
    dest.mkdir(parents=True, exist_ok=True)
    rom = (args.roms/f'Pokemon-Journey-Gen1-4-{ed}.gba').resolve()
    rows = [inspect(core, ed, rom, dest, path) for path in STAGES]
    (dest/'registro.json').write_text(json.dumps(rows, indent=2))
