"""Capture native v10 batteries and replay both sides of the port and five legacy lodges."""
import argparse
import csv
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(HERE.parent/'fechamento'), str(ROOT/'mods/hoenn/porygon-prayer')]
from preparar_save import prepare
from auditar_rom import index
from test_native import Run

FIELD = 0x081a7a31
AVATAR = 0x02001560
GRID = 0x03002610
GROUPS = 0x1516c90
CUTS = {
    'oeste': ('JourneyAtlasSea115', 3, 1),
    'centro': ('JourneyAtlasSea116', 3, 2),
    'leste': ('JourneyAtlasSea081', 16, 10),
}
OVERLAPS = {
    'nadador-5': ('JourneyAtlasScene019', 20, 14),
    'nadador-86': ('JourneyAtlasSea137', 6, 1),
    'nadador-59': ('JourneyAtlasScene021', 46, 3),
}
POCKETS = {
    'enseada-oeste': ('JourneyAtlasScene016', 8, 8),
    'enseada-leste': ('JourneyAtlasScene016', 52, 15),
    'terra-oeste': ('JourneyAtlasScene016', 10, 9),
    'terra-leste': ('JourneyAtlasScene016', 28, 9),
}
# map, x, y, outgoing button, destination, x, y, return button
CONTROLS = {
    'porto-norte': ('JourneyRoute12Shipyard',2,0,'up','JourneyAtlasCoast07',3,7,'down'),
    'porto-sul': ('JourneyRoute12Shipyard',30,59,'down','JourneyAtlasCoast08',4,0,'up'),
    'destino-oeste': ('JourneyAtlasSea137',4,3,'right','JourneyAtlasSea137',5,3,'left'),
    'destino-centro': ('JourneyAtlasScene021',49,6,'left','JourneyAtlasScene021',48,6,'right'),
    'destino-leste': ('JourneyAtlasSea095',28,2,'down','JourneyAtlasSea095',28,3,'up'),
}
LODGES = ('JourneyRoute12SailorsLodge','JourneyCinnabarSailorsLodge','JourneyMossdeepSailorsLodge',
          'JourneyPalletTownPortLodge','JourneyRoute19PortLodge')


def read_rows(path):
    with path.open() as f:
        return list(csv.DictReader(f, delimiter='\t'))


def edition_digest(edition, rom):
    digest = sha256(rom).hexdigest()
    matrix = json.loads((ROOT/'mods/hoenn/gen1-4-atlas-campaign/validation.json').read_bytes())['editions']
    if digest != matrix[edition]['rom_sha256']:
        raise ValueError(('Expected published campaign ROM', edition, digest))
    return digest


def observe(run, surf=True):
    x,y = run.position()
    core = run.c
    word = core.read16(core.read32(GRID+8) + 2*((y+7)*core.read32(GRID)+x+7)) & 0xffff
    assert word >> 12 == (1 if surf else 3) and not word & 0xc00
    assert bool(core.read8(AVATAR) & 8) == surf
    assert run.var(0x40dc) == 10
    return dict(map=list(run.location()), xy=[x,y], word=word, geometry=10, surf=surf)


def cross_door(run, key, target):
    for _ in range(8):
        run.c.frames(3,key)
        run.c.frames(48,0)
        if run.location() == target:
            run.c.frames(80,0)
            assert run.unlocked()
            return list(run.position())
    raise AssertionError(('Door did not lead to expected map',run.location(),run.position(),target))


def record(edition, rom, library, output):
    raw = rom.read_bytes()
    digest = edition_digest(edition, raw)
    registry = read_rows(HERE.parent/'fechamento/registro.tsv')
    ids = {r['mapa']:(int(r['grupo']),int(r['numero'])) for r in registry}
    names = {v:k for k,v in ids.items()}
    maps = index(raw,registry,GROUPS)
    core = ctypes.CDLL(str(library.resolve()))
    core.image.restype = ctypes.c_void_p
    output.mkdir(parents=True, exist_ok=True)
    cases = {}
    # Only prepare the initial positions. Native gameplay performs each step, SAVE and Continue.
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        seed = folder/'start.sav'
        for case,spec in (CUTS | OVERLAPS | POCKETS | CONTROLS).items():
            name,x,y = spec[:3]
            surf = not case.startswith('terra-')
            seed.write_bytes(prepare(edition,'surf' if surf else 'terra',name,x,y))
            run = Run(core,rom,seed,folder,FIELD)
            try:
                start = observe(run,surf)
                assert (run.location(),run.position()) == (ids[name],(x,y))
                if case not in CONTROLS:
                    run.walk('right',1)
                    assert (run.location(),run.position()) == (ids[name],(x+1,y))
                    saved = observe(run,surf)
                    battery_sha = run.save_continue(output/(case+'.sav'))
                    continued = observe(run,surf)
                    assert saved == continued
                    cases[case] = dict(start=start, saved=saved, continued=continued, save_sha256=battery_sha)
                else:
                    go,other,tx,ty,back = spec[3:]
                    run.walk(go,1)
                    arrived = observe(run,surf)
                    assert (run.location(),run.position()) == (ids[other],(tx,ty))
                    run.walk(back,1)
                    returned = observe(run,surf)
                    assert returned == start
                    cases[case] = dict(start=start, arrival=arrived, returned=returned)
            finally:
                core.stop()
            print(edition,case,flush=True)
        for name in LODGES:
            loc = ids[name]
            assert not any(loc == (w[5],w[4]) for _,_,doors,_ in maps.values() for w in doors)
            doors = maps[loc][2]
            x,y,_,door_id,num,group = doors[len(doors)//2]
            coast = (group,num)
            ex,ey,_,_,terminal_num,terminal_group = maps[coast][2][door_id]
            terminal = (terminal_group, terminal_num)
            seed.write_bytes(prepare(edition,'terra',name,x,y-1))
            run = Run(core,rom,seed,folder,FIELD)
            try:
                assert (run.location(),run.position()) == (loc,(x,y-1))
                battery_sha = run.save_continue(output/(name+'.sav'))
                assert (run.location(),run.position()) == (loc,(x,y-1))
                outside = cross_door(run,128,coast)
                assert outside == [ex,ey+1]
                inside = cross_door(run,64,terminal)
                returned = cross_door(run,128,coast)
                assert returned == outside
                cases[name] = dict(save_sha256=battery_sha, from_xy=[x,y-1], quay=names[coast], exit_xy=outside,
                                   terminal=names[terminal], entrance_xy=inside, returned=returned)
            finally:
                core.stop()
            print(edition,name,flush=True)
    (output/'resultado.json').write_text(json.dumps(dict(edition=edition,rom_sha256=digest,cases=cases),indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('edition', choices=['Normal','Hard'])
    for arg in ('rom','library','output'):
        parser.add_argument(arg,type=Path)
    args = parser.parse_args()
    record(args.edition,args.rom,args.library,args.output)
