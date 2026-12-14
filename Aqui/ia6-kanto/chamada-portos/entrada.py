"""Test the Silph entrance on foot starting two squares south of the door."""
import argparse
import ctypes
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from saffron import STAGES
from visitas import AQUI, FIELD, UP, Regional, digest


def doorway(core, ed, rom, output, path):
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
            g.warp((37,10),33,32)
            core.frames(100,0)
            g.photo(tag+'-aproximacao')
            row = dict(name=path, rom=digest(rom), seed=digest(save), before=g.progress(),
                       won=g.flag(0x181b), rescue=g.flag(0x19f5), actors=g.actors())
            for i in range(2):
                g.press(UP,12,240)
                if g.location() != (37,10) or not g.unlocked():
                    break
            core.frames(240,0)
            g.photo(tag+'-porta')
            row.update(loc=g.location(), xy=g.position(), free=g.unlocked(),
                       inside=g.actors(), actions=g.inputs)
            assert g.progress() == row['before'] and g.flag(0x181b) == row['won']
            print(ed, path, row['loc'], row['xy'], row['free'], flush=True)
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
    stages = STAGES + [order+"/torre/"+key for order in "AB" for key in ("torre-1125","resgate")]
    rows = [doorway(core, ed, rom, dest, path) for path in stages]
    (dest/'entrada.json').write_text(json.dumps(rows, indent=2))
