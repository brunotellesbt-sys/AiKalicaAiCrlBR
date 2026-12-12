"""Check the final cartridges' nine barriers, return trips, seams and v9 saves in mGBA."""
import argparse
from collections import deque
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT/'tools/hoenn'), str(HERE.parent/'porygon-prayer')]
sys.path.insert(0, str(HERE.parent / 'gen1-4-dewford-ivs'))
from test_services import Services
from test_native import Run
from validate_atlas_approved_routes import A_TRIP, B_TRIP, TRIP, BARRIERS
from verify_atlas_approved_routes import DIRECTORY, LAYOUTS, SAVES

BASE = 0x08000000
GRID = 0x03002610
FIELD = 0x081a7a31
DIRECTIONS = {(1,0):16, (-1,0):32, (0,-1):64, (0,1):128}


def world(rom):
    layouts = {name:(packed, ox, oy, w) for packed,(name,ox,oy,w) in LAYOUTS.items()}
    # Sea170 immediately north of Sea187 shares its western edge.
    layouts['JourneyAtlasSea170'] = (91*256+70,1280,498,18)
    water = set()
    names = {}
    for name,(packed, ox, oy, width) in layouts.items():
        group, number = divmod(packed,256)
        table, = struct.unpack_from('<I', rom, 0x1516c90 + 4*group)
        header, = struct.unpack_from('<I', rom, table-BASE + 4*number)
        layout, = struct.unpack_from('<I',rom,header-BASE)
        w,h,_,blocks = struct.unpack_from('<4I',rom,layout-BASE)
        assert w == width
        for y in range(h):
            for x in range(w):
                word, = struct.unpack_from('<H',rom,blocks-BASE+2*(y*w+x))
                point = ox+x,oy+y
                names[point] = (name,x,y)
                if word == 0x112b:
                    water.add(point)
    return layouts, names, water


def path(start, end, water):
    parents = {start:None}
    queue = deque([start])
    while end not in parents and queue:
        x,y = queue.popleft()
        for dx,dy in DIRECTIONS:
            point = x+dx,y+dy
            if point not in parents and (point in water or point == end):
                parents[point] = (x,y)
                queue.append(point)
    route = [end]
    while route[-1] != start:
        route.append(parents[route[-1]])
    return route[::-1]


def test_rom(library, rom_path, output, version=10):
    raw = rom_path.read_bytes()
    if version == 11:
        manifest = json.loads((HERE.parent / 'gen1-4-campaign-v11/validation.json').read_bytes())
        assert sha256(raw).hexdigest() in {record['rom_sha256'] for record in manifest.values()}
    layouts, names, water = world(raw)
    ids = {name:divmod(row[0],256) for name,row in layouts.items()}
    core = ctypes.CDLL(str(library.resolve()))
    core.image.restype = ctypes.c_void_p
    result = dict(rom_sha256=sha256(raw).hexdigest(), saves={}, barriers=[], trips={}, crossings=[])

    def coord(node):
        name,x,y = node
        _,ox,oy,_ = layouts[name]
        return ox+x,oy+y

    def grid(x,y):
        width = core.read32(GRID)
        pointer = core.read32(GRID+8)
        return core.read16(pointer + 2*((y+7)*width+x+7))

    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        for lane,(_, (location, xy)) in SAVES.items():
            source = DIRECTORY / ('v9.sav' if lane == 'E' else f'v9-{lane}.sav')
            run = Run(core, rom_path, source, folder, FIELD)
            try:
                expected = (tuple(location),tuple(xy),version)
                def state():
                    return run.location(),run.position(),run.var(0x40dc)
                first = state()
                assert first == expected
                # v9 batteries can require explicit confirmation before overwrite.
                save = Services(run).save_and_continue(folder/f'v{version}-{lane}.sav')
                assert state() == expected
                result['saves'][lane] = dict(first=first, second=state(), saved_sha256=save)
            finally:
                core.stop()
        run = Run(core, rom_path, folder/f'v{version}-E.sav', folder, FIELD)
        try:
            # Mark the 96 Atlas swimmers defeated in this disposable traversal save.
            flags = core.read32(0x030052cc) + 0x1e30
            for flag in range(4192, 4192 + 96):
                offset = flags + flag // 8
                core.write8(offset, core.read8(offset) | (1 << (flag % 8)))
            def start(node):
                name,x,y = node
                run.warp(ids[name],x,y)
                core.write8(0x0203bd5c,1)  # Suppress random encounters during the route measurement.
            for label,node,dx,dy,key in BARRIERS:
                start(node)
                name,x,y = node
                assert grid(x+dx,y+dy) == 0x1643
                run.press(key,90,30)
                assert (run.location(),run.position()) == (ids[name],(x,y)), label
                result['barriers'].append(label)
            for lane,trip in [('A',A_TRIP),('B',B_TRIP),('E',TRIP)]:
                start(trip[0])
                waypoints = list(trip) + list(trip[-2::-1])
                visits, steps = [trip[0]], 0
                for left,right in zip(waypoints,waypoints[1:]):
                    route = path(coord(left),coord(right),water)
                    for origin,dest in zip(route,route[1:]):
                        prev,x,y = names[origin]
                        name,tx,ty = names[dest]
                        dx,dy = dest[0]-origin[0],dest[1]-origin[1]
                        if prev != name:
                            offsets = [(i,j) for j in range(-2,3) for i in range(-2,3)
                                       if names.get((dest[0]+i,dest[1]+j),(None,))[0] == name]
                            before = [grid(x+dx+i,y+dy+j) for i,j in offsets]
                        key = DIRECTIONS[dx,dy]
                        if origin == coord(A_TRIP[-1]) and dest in water:
                            core.frames(100,0)
                            run.press(key,16,30)
                            for _ in range(12):
                                if core.read8(0x02001560) & 8:
                                    break
                                run.press(1,1,100)
                            core.frames(100,0)
                        for _ in range(100):
                            if (run.location(),run.position()) == (ids[name],(tx,ty)):
                                break
                            core.frames(1,key)
                        else:
                            raise ValueError((lane,names[origin],names[dest],run.location(),run.position()))
                        core.frames(24,0)
                        if prev != name:
                            assert len(offsets) >= 9 and before == [grid(tx+i,ty+j) for i,j in offsets]
                            result['crossings'].append([prev,name,len(offsets)])
                        steps += 1
                    visits.append(right)
                    if lane == 'A' and right == A_TRIP[-1]:
                        assert not core.read8(0x02001560) & 8
                        result['dry_landing'] = right
                result['trips'][lane] = dict(waypoints=visits, steps=steps)
        finally:
            core.stop()
    assert len(result['crossings']) == 8
    output.write_text(json.dumps(result,indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('library','rom','output'):
        parser.add_argument(arg,type=Path)
    parser.add_argument('--version', type=int, choices=(10, 11), default=10)
    args = parser.parse_args()
    test_rom(args.library,args.rom,args.output,args.version)
