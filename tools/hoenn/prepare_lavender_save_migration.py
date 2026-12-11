"""Rescue Gen 1–4 batteries once after the Lavender coastal cut."""
import argparse
from collections import Counter
import csv
import hashlib
from pathlib import Path
import re

from atlas_surf_geometry import chunk_water
from atlas_surf_route_borders import _neighbor
from atlas_surf_source import CARDINAL, Source
from candidate_layer import Layer
from prepare_atlas_approved_routes import BEFORE_FRONTIER, FRONTIER, LAYER as ATLAS
from prepare_lavender_coast_cut import LAYER as CUT_LAYER, TRAINERS, plan_cut

LAYER = 'lavender-save-migration'
PROOF = Path(__file__).resolve().parents[2]/'Aqui/provas-gen1-4/ia3/lavender-v10/resgates.tsv'
PROOF_SHA = 'e5878d605808139f3050533f55bc40b5001536de26ff2a709d70fde7abef3626'
SHORES_SHA = '758c70ea710ea04bb3bc53f9aa4c9fa24e63e8d0ad037e853788d8b6ef9f0756'
CURRENT = 'JOURNEY_SEVII_GEOMETRY_VERSION_CURRENT'


def once(text, original, replacement):
    if text.count(original) != 1:
        raise ValueError(('Unexpected save migration source',original))
    return text.replace(original,replacement)


def stranded_shores(source, plan, cut):
    """Include land in the flood. Even a one-way exit rules out a forced rescue."""
    name = 'JourneyAtlasScene016'
    row, = (r for r in plan['chunks'] if r['name'] == name)
    if any(source.maps[name][key] for key in ('warp_events','coord_events','bg_events','object_events')):
        raise ValueError('Review the island events before relocating saved players')
    surviving = {(x,y) for x,y in chunk_water(row) if (name,x,y) not in cut}
    remaining = {(x,y) for y in range(row['height']) for x in range(row['width'])
                 if not source.word(name,x,y) & 0xc00}
    result = set()
    while remaining:
        queue = [remaining.pop()]
        exit_found = False
        for x,y in queue:
            for dx,dy in CARDINAL.values():
                other = _neighbor(source,name,x,y,dx,dy)
                if other is None:
                    continue
                dest,xx,yy = other
                if dest != name:
                    if not source.word(*other) & 0xc00:
                        exit_found = True
                elif (xx,yy) in remaining:
                    remaining.remove((xx,yy))
                    queue.append((xx,yy))
        if surviving.intersection(queue) and not exit_found:
            result.update((name,x,y) for x,y in queue)
    if result & cut or len(result) != 355:
        raise ValueError('Unexpected bounds of the stranded native shores')
    return result


def rescue_intervals(source, plan, cut, reader):
    covered = set()
    spans = []
    rows = {r['name']:r for r in plan['chunks']}
    targets = set()
    for r in reader:
        name = r['mapa']
        y,left,right = map(int,(r['y'],r['x_inicio'],r['x_fim_exclusivo']))
        target = (r['destino'],int(r['x_destino']),int(r['y_destino']))
        points = {(name,x,y) for x in range(left,right)}
        if not points or points & covered or not points <= cut:
            raise ValueError(('Invalid rescue interval', r))
        covered.update(points)
        targets.add(target)
        spans.append((name,y,left,right,target))
    if covered != cut:
        raise ValueError('Incomplete cut coverage')
    occupied = set()
    for script,name,x,y in TRAINERS.values():
        if [(e['script'],e['x'],e['y']) for e in source.maps[name]['object_events']] != [(script,x,y)]:
            raise ValueError(('Swimmer destination changed',script))
        occupied.add((name,x,y))
        # Arrive alongside the new trainer, outside their line of sight.
        event, = source.maps[name]['object_events']
        facing = event['movement_type'].removeprefix('MOVEMENT_TYPE_FACE_').lower()
        dx,dy = CARDINAL[facing]
        target = (name,x-1,y) if dy else (name,x,y+1)
        spans.append((name,y,x,x+1,target))
        targets.add(target)
    for name,x,y in targets:
        if ((name,x,y) in occupied | cut or (x,y) not in chunk_water(rows[name])
                or source.word(name,x,y) != 0x112b or not source.water(name,x,y)):
            raise ValueError(('Unsafe Surf destination',name,x,y))
    if covered & occupied:
        raise ValueError('Swimmer overlaps the cut')
    return spans


def render(source, spans):
    targets = sorted({dest for *_,dest in spans})
    output = ['static const struct { u16 map; u8 x, y; } sLavenderTargets[] = {']
    for name,x,y in targets:
        output.append(f'    {{{source.identities[name]}, {x}, {y}}},')
    output += ['};','','static const struct { u16 map; u8 y, left, end, target; } sLavenderRows[] = {']
    for name,y,left,right,target in spans:
        if not (0 <= y <= 255 and 0 <= left < right <= 255):
            raise ValueError('Rescue interval exceeds native representation')
        output.append(f'    {{{source.identities[name]}, {y}, {left}, {right}, {targets.index(target)}}},')
    output.extend(['};',''])
    return '\n'.join(output)


def stage(directory):
    source = Source(directory)
    atlas = source.js('.journey-'+ATLAS)
    parent = source.js('.journey-'+CUT_LAYER)
    if atlas['parent'] != FRONTIER or parent['parent'] != ATLAS:
        raise ValueError('Expected the Gen 1–4 Frontier build with the Lavender cut')
    layer = Layer(directory,LAYER,[*BEFORE_FRONTIER,FRONTIER,ATLAS,CUT_LAYER])
    for path,digest in parent['prepared_sha256'].items():
        if hashlib.sha256(source.read(path)).hexdigest() != digest:
            raise ValueError(('Coastal source differs from its marker',path))
    if (existing := layer.existing()):
        if existing.get('interval_sha256') != PROOF_SHA or existing.get('shore_interval_sha256') != SHORES_SHA:
            raise ValueError('Rebuild this older private prototype from the Lavender cut')
        return existing
    plan = atlas['geometry_plan']
    cut = plan_cut(plan)
    if Counter(n for n,x,y in cut) != {n:r['cut'] for n,r in parent['maps'].items()}:
        raise ValueError('The retired positions differ from the applied coastal cut')
    stranded = stranded_shores(source,plan,cut)
    intervals = []
    for path,sha in [(PROOF,PROOF_SHA),(PROOF.with_name('enseadas.tsv'),SHORES_SHA)]:
        if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
            raise ValueError(('The published-cartridge rescue table changed',path))
        with path.open() as file:
            intervals.extend(csv.DictReader(file,delimiter='\t'))
    spans = rescue_intervals(source,plan,cut | stranded,intervals)
    path = 'src/load_save.c'
    old = source.read(path).decode()
    # An earlier migration must never move a battery into a newly retired position.
    table = old.split('sJourneyPrunedRouteMoves[] = {',1)[1].split('};',1)[0]
    prior = re.findall(r'\{(\d+), (\d+), (\d+), (\d+), (\d+), (\d+), (\d+)\}',table)
    forbidden = {(source.identities[n],x,y) for n,y,left,right,_ in spans for x in range(left,right)}
    if len(prior) != 1585 or any(tuple(map(int,r[3:6])) in forbidden for r in prior):
        raise ValueError('Historical rescue destinations require composition')
    fn = 'static bool32 JourneyPrunedRouteMove('
    text = once(old,fn,render(source,spans)+'\n'+fn)
    loop = '    for (i = first; i < ARRAY_COUNT(sJourneyPrunedRouteMoves); i++)'
    text = once(text,loop,'''    for (i = 0; i < ARRAY_COUNT(sLavenderRows); i++)
    {
        if (sLavenderRows[i].map == map && sLavenderRows[i].y == y
         && x >= sLavenderRows[i].left && x < sLavenderRows[i].end)
        {
            u8 target = sLavenderRows[i].target;
            move->newGroup = sLavenderTargets[target].map >> 8;
            move->newNum = sLavenderTargets[target].map & 255;
            move->dx = sLavenderTargets[target].x - x;
            move->dy = sLavenderTargets[target].y - y;
            move->elevation = 1;
            move->mode = 2;
            return TRUE;
        }
    }
''' + loop)
    text = once(text,'u32 first = version < 9 ? 0 : 877;',
                'u32 first = version >= 10 ? ARRAY_COUNT(sJourneyPrunedRouteMoves) : (version < 9 ? 0 : 877);\n'
                '    u16 map;')
    text = once(text,'if (version >= 10)',f'if (version >= {CURRENT})')
    changed = sorted(set(TRAINERS) | {r[1] for r in TRAINERS.values()})
    guard = 'else if ((version < 9 && map == 23834)\n'
    for name in changed:
        guard += f'          || map == {source.maps[name]["id"]}\n'
    # Map identity must be tested after the version-8 and earlier save transforms.
    hook = '    JourneyMigrateSeviiSaveGeometryVersion8();'
    text = once(text,hook,hook+'\n    map = ((u16)(u8)location->mapGroup << 8) | (u8)location->mapNum;')
    text = once(text,'else if (version < 9 && (((u16)(u8)location->mapGroup << 8) | (u8)location->mapNum) == 23834)',
                guard.rstrip()+')')
    text = once(text,'VarSet(VAR_JOURNEY_SEVII_GEOMETRY_VERSION, 10);',
                f'VarSet(VAR_JOURNEY_SEVII_GEOMETRY_VERSION, {CURRENT});')
    layer.stage(path,text)
    header = 'include/constants/vars.h'
    layer.stage(header,once(source.read(header).decode(),CURRENT+'           8',CURRENT+'           11'))
    source.assert_unchanged()
    return layer.finish(parent=CUT_LAYER,geometry_version=11,retired=len(cut),
                        stranded=len(stranded),swimmer_overlaps=len(TRAINERS),
                        interval_sha256=PROOF_SHA,shore_interval_sha256=SHORES_SHA)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    print(stage(parser.parse_args().source))
