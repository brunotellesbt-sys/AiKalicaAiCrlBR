"""Play the surviving port, three reefs and the main corridor on the private candidate."""
import argparse
from collections import deque
import ctypes
import json
from pathlib import Path
import tempfile
from PIL import Image
from gravar import CONTROLS, GRID, Run, prepare
from validar_migracao import TARGETS, digest, profile, symbols
from atlas_surf_geometry import chunk_water
from atlas_surf_source import CARDINAL, Source
from atlas_surf_route_borders import _neighbor
from prepare_lavender_coast_cut import plan_cut
from validate_lavender_coast_cut import BARRIERS
from validate_atlas_approved_routes import capture_atlas
from validate_atlas_route_pruning_native import bind_chart_and_blocks


def route(view):
    start,end = TARGETS['oeste'],TARGETS['centro']
    plan = view.js('.journey-atlas-approved-routes')['geometry_plan']
    cut = plan_cut(plan)
    cells = set()
    for row in plan['chunks']:
        name = row['name']
        if name not in (start[0],end[0]):
            continue
        cells.update((name,x,y) for x,y in chunk_water(row) if view.water(name,x,y))
        for e in view.maps[name]['object_events']:
            dx,dy = CARDINAL[e['movement_type'].removeprefix('MOVEMENT_TYPE_FACE_').lower()]
            for i in range(int(e['trainer_sight_or_berry_tree_id'])+1):
                cells.discard((name,e['x']+dx*i,e['y']+dy*i))
    cells -= cut
    previous = {start:None}
    queue = deque([start])
    while queue and end not in previous:
        point = queue.popleft()
        for direction,(dx,dy) in CARDINAL.items():
            dest = _neighbor(view,*point,dx,dy)
            if dest not in cells or dest in previous or _neighbor(view,*dest,-dx,-dy)!=point:
                continue
            previous[dest] = point,direction
            queue.append(dest)
    steps=[]
    q=end
    while q!=start:
        parent,direction=previous[q]
        steps.append((parent,direction,q))
        q=parent
    return steps[::-1]


def replay(edition,source,old_rom,library,migrated,output):
    output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        folder=Path(td)
        table=symbols(source)
        profile(source,old_rom,edition,table,folder)
        view=Source(source)
        itinerary=route(view)
        core=ctypes.CDLL(str(library.resolve()))
        core.image.restype=ctypes.c_void_p
        observed=[]
        reverse={'down':'up','up':'down','left':'right','right':'left'}
        rom=folder/'pokeemerald.gba'
        sha = digest(rom)
        def boot(save):
            return Run(core,rom,save,folder,table['CB2_Overworld'][0]|1)
        def at(point):
            n,x,y=point
            return (game.location()==divmod(view.identities[n],256) and game.position()==(x,y)
                    and game.var(0x40dc)==11 and bool(core.read8(table['gPlayerAvatar'][0])&8))
        def picture(name):
            image = Image.frombytes('RGBA',(240,160),ctypes.string_at(core.image(),240*160*4))
            image.convert('RGB').save(output/(name+'.png'))
        blocks = bind_chart_and_blocks(Source(folder),list(view.js('.journey-lavender-coast-cut')['maps'])
                    + ['JourneyRoute12Shipyard','JourneyAtlasCoast07','JourneyAtlasCoast08'],
                    view.js('.journey-lavender-coast-cut')['art_sha256'])
        controls = {}
        for case in ('porto-norte','porto-sul',*BARRIERS):
            start = CONTROLS[case][:3] if case in CONTROLS else BARRIERS[case][0]
            seed=folder/'v10.sav'
            seed.write_bytes(prepare(edition,'surf',*start))
            game=boot(seed)
            try:
                assert at(start) and game.unlocked(),(case,game.position(),game.location())
                if case in BARRIERS:
                    dx,dy = BARRIERS[case][1]
                    n,x,y = start
                    word = core.read16(core.read32(GRID+8)+2*((y+dy+7)*core.read32(GRID)+x+dx+7))
                    assert word==view.word(n,x+dx,y+dy) and word&0xc00
                    game.press({(0,-1):64,(-1,0):32}[dx,dy],hold=90,wait=30)
                    assert at(start) and game.unlocked()
                    controls[case]=dict(start=start,reef=[x+dx,y+dy,word],held_frames=90)
                else:
                    go,other,tx,ty,back = CONTROLS[case][3:]
                    game.walk(go,1)
                    assert at((other,tx,ty))
                    game.walk(back,1)
                    assert at(start)
                    controls[case]=[start,(other,tx,ty),start]
                picture(case)
            finally:
                core.stop()
        try:
            game=boot(migrated)
            assert at(itinerary[0][0])
            for a,key,b in itinerary+[(b,reverse[key],a) for a,key,b in reversed(itinerary)]:
                assert at(a)
                game.walk(key,1)
                core.frames(35,0)
                assert at(b),(b,key,game.location(),game.position())
                observed.append([key,*b])
            capture_atlas(dict(lib=core,s={k:v[0] for k,v in table.items()},press=game.press,
                               step=lambda frames:core.frames(frames,0),picture=picture))
        finally:
            core.stop()
        (output/'corredor.json').write_text(json.dumps(dict(rom_sha256=sha,elf_sha256=digest(source/'pokeemerald.elf'),
            save_sha256=digest(migrated),compiled=blocks,controls=controls,start=itinerary[0][0],steps=observed,
            captures={p.name:digest(p) for p in sorted(output.glob('*.png'))}),indent=2)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('edition',choices=['Normal','Hard'])
    for arg in ('source','old_rom','library','migrated','output'):
        p.add_argument(arg,type=Path)
    a=p.parse_args()
    replay(a.edition,a.source,a.old_rom,a.library,a.migrated,a.output)
