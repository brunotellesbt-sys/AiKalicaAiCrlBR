"""Rebuild the Lavender rescue intervals from the two published v10 cartridges."""
import argparse
from collections import deque
from itertools import groupby
from pathlib import Path
import struct
import sys

from gravar import GROUPS, HERE, ROOT, edition_digest, read_rows

sys.path.insert(0, str(ROOT/'tools/hoenn'))
from atlas_surf_geometry import chunk_water
from atlas_surf_source import Source
from prepare_lavender_coast_cut import plan_cut
from prepare_lavender_save_migration import stranded_shores

TARGETS = (('JourneyAtlasSea137',4,3), ('JourneyAtlasScene021',49,6), ('JourneyAtlasSea095',28,2))
DIRECTIONS = ((0,1,1),(0,-1,2),(-1,0,3),(1,0,4))


def intervals(source, rom, edition, *, shores=False):
    edition_digest(edition, rom)
    plan = source.js('.journey-atlas-approved-routes')['geometry_plan']
    removed = plan_cut(plan)
    registry = read_rows(HERE.parent/'fechamento/registro.tsv')
    from auditar_rom import index
    records = index(rom, registry, GROUPS)
    names = {divmod(i,256):name for name,i in source.identities.items()}
    dimensions = {r['mapa']:(int(r['largura']),int(r['altura'])) for r in registry}
    rows = {r['name']:r for r in plan['chunks']}
    stranded = stranded_shores(source,plan,removed) if shores else set()
    cells = set(removed) | stranded
    for target, x, y in TARGETS:
        ox,oy = rows[target]['origin']
        for name,row in rows.items():
            rx,ry = row['origin']
            tx,ty = ox+x-rx,oy+y-ry
            if -8 <= tx < row['width']+8 and -8 <= ty < row['height']+8:
                cells.update((name,px,py) for px,py in chunk_water(row)
                             if max(abs(px-tx),abs(py-ty)) <= 8)

    def ptr(offset):
        return struct.unpack_from('<I',rom,offset)[0] - 0x08000000

    def word(name,x,y):
        group,num = divmod(source.identities[name],256)
        layout = ptr(ptr(ptr(GROUPS+4*group)+4*num))
        grid = ptr(layout+12)
        return struct.unpack_from('<H',rom,grid+2*(y*dimensions[name][0]+x))[0]

    if any(word(*p) != source.word(*p) or word(*p)&0xc00 for p in stranded):
        raise ValueError('Mismatch between pre-cut and post-cut shore tiles')
    cells = {p for p in cells if p in stranded or word(*p) == 0x112b}
    if not removed <= cells or not set(TARGETS) <= cells-removed:
        raise ValueError('Original Surf terrain differs from the approved mask')

    def step(point, dx, dy, direction):
        name,x,y = point
        w,h = dimensions[name]
        x,y = x+dx,y+dy
        if 0<=x<w and 0<=y<h:
            return name,x,y
        for d,offset,g,n in records[divmod(source.identities[name],256)][1]:
            if d != direction:
                continue
            other = names[g,n]
            tw,th = dimensions[other]
            xx = x-offset if dy else (x-w if dx>0 else x+tw)
            yy = y-offset if dx else (y-h if dy>0 else y+th)
            if 0<=xx<tw and 0<=yy<th:
                return other,xx,yy

    owner = {target:target for target in TARGETS}
    queue = deque(TARGETS)
    while queue:
        point = queue.popleft()
        for dx,dy,d in DIRECTIONS:
            neighbor = step(point,dx,dy,d)
            if neighbor in cells and neighbor not in owner and step(neighbor,-dx,-dy,(2,1,4,3)[d-1]) == point:
                owner[neighbor] = owner[point]
                queue.append(neighbor)
    requested = stranded if shores else removed
    if not requested <= owner.keys():
        raise ValueError('Disconnected retired cells')
    lines = ['mapa\ty\tx_inicio\tx_fim_exclusivo\tdestino\tx_destino\ty_destino']
    for (name,y), group in groupby(sorted((n,y,x) for n,x,y in requested), lambda p:p[:2]):
        for (_,target), span in groupby(enumerate(group), lambda row:(row[1][2]-row[0],owner[name,row[1][2],y])):
            xs = [point[2] for _,point in span]
            lines.append('\t'.join(map(str,(name,y,xs[0],xs[-1]+1,*target))))
    return '\n'.join(lines)+'\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('source','normal','hard','output'):
        parser.add_argument(arg,type=Path)
    parser.add_argument('--shores',action='store_true')
    args = parser.parse_args()
    src = Source(args.source)
    a = intervals(src,args.normal.read_bytes(),'Normal',shores=args.shores)
    b = intervals(src,args.hard.read_bytes(),'Hard',shores=args.shores)
    if a != b:
        raise ValueError('Rescue mappings differ by edition')
    args.output.write_text(a)
