"""Retire the two coastal spurs and their shelf west of Lavender's Surf lane."""
import argparse
from collections import defaultdict
from copy import deepcopy
import json
from pathlib import Path
import struct

from atlas_surf_background import HEADER, cells, render
from atlas_surf_geometry import chunk_water, rasterize
from atlas_surf_route_borders import _native_core_rectangles, _neighbor, _runs
from atlas_surf_source import CARDINAL, Source
from atlas_surf_truth import decode_atlas
from candidate_layer import Layer
from prepare_atlas_approved_routes import ARENA, BEFORE_ARENA, BEFORE_FRONTIER, FRONTIER, LAYER as PARENT
from prepare_atlas_route_pruning import ART, edit_atlas

LAYER = 'lavender-coast-cut'
WEST = {(x, y) for x in (74, 75) for y in range(56, 60)}
CENTRE = {(81, y) for y in range(54, 60)}
SHELF = {(x, 54) for x in range(87, 95)} | {(x, 55) for x in range(82, 95)}
CUT = WEST | CENTRE | SHELF
COASTS = {'JourneyAtlasCoast25': 'Route13_Frlg', 'JourneyAtlasCoast26': 'Route14_Frlg'}
# Each destination lies on surviving water, with the original facing and sight range.
TRAINERS = {
    'JourneyAtlasSea092': ('JourneyAtlasSwimmer5', 'JourneyAtlasScene019', 21, 14),
    'JourneyAtlasSea115': ('JourneyAtlasSwimmer86', 'JourneyAtlasSea137', 7, 1),
    'JourneyAtlasSea116': ('JourneyAtlasSwimmer59', 'JourneyAtlasScene021', 47, 3),
}


def plan_cut(plan):
    pixels = set(map(tuple, plan['route_pixels']))
    if not CUT <= pixels:
        raise ValueError('Missing coastal route on the parent')
    bounds = dict(scale=plan['scale'], corridor_width=plan['corridor_width'])
    removed = rasterize(pixels, **bounds) - rasterize(pixels - CUT, **bounds)
    result = set()
    claimed = set()
    for row in plan['chunks']:
        ox, oy = row['origin']
        for x, y in removed:
            if ox <= x < ox + row['width'] and oy <= y < oy + row['height']:
                if (x, y) in claimed:
                    raise ValueError(('Overlapping map layouts', x, y))
                claimed.add((x, y))
                result.add((row['name'], x-ox, y-oy))
    if claimed != removed:
        raise ValueError('Missing physical map for coastal route')
    return result


def stage(source_dir):
    source = Source(source_dir)
    campaign = json.loads(source.read('.journey-' + PARENT))['parent']
    prior = {ARENA: BEFORE_ARENA, FRONTIER: BEFORE_FRONTIER}[campaign]
    layer = Layer(source_dir, LAYER, [*prior, campaign, PARENT])
    existing = layer.existing()
    if existing:
        return existing
    parent = source.js('.journey-' + PARENT)
    metadata = source.js('.journey-atlas-surf-layout')
    plan = parent['geometry_plan']
    cut = plan_cut(plan)
    by_map = defaultdict(set)
    for name, x, y in cut:
        by_map[name].add((x, y))
    rows = {r['name']: r for r in plan['chunks']}
    donors = {r['map']: r for r in metadata['geometry']['chunks']}
    background = {n: cells(r) for n, r in rows.items()}
    bindings = {b['adapter']: b['native_map'] for b in metadata['adapter_plan']['bindings']}
    art = source.read(ART).decode()
    if decode_atlas(art).array_sha256 != parent['art_sha256']:
        raise ValueError('The input chart differs from the approved release')
    chart, hashes = edit_atlas(art, CUT)
    layer.stage(ART, chart)

    def neighbors(point):
        return [other for dx, dy in CARDINAL.values()
                if (other := _neighbor(source, *point, dx, dy)) is not None]

    def playable(point):
        name, x, y = point
        return (point not in cut and (x, y) not in background.get(name, ())
                and not source.word(*point) & 0xc00)

    changed = {}
    for name, points in sorted(by_map.items()):
        row, donor = rows[name], donors[name]
        word, reef = donor['water_word'], donor['reef_word']
        layout = source.layout(name)
        if [layout[k] for k in ('primary_tileset', 'secondary_tileset')] != donor['donor_banks']:
            raise ValueError(('Wrong coastal graphics bank', name))
        water = chunk_water(row)
        if not points <= water or any(source.word(name, x, y) != word for x, y in points):
            raise ValueError(('Cut does not match original Surf water', name))
        if row['kind'] == 'adapter':
            if name not in COASTS or bindings[name] != COASTS[name]:
                raise ValueError(('Unexpected native coast', name))
            protected = []
        else:
            protected = _native_core_rectangles(source, row)
        edge = {(x, y) for px, py in points for n, x, y in neighbors((name, px, py))
                if n == name and source.word(n, x, y) == reef}
        before = source.words(name)
        after = list(before)
        scenery = set(background[name])
        for x, y in points | edge:
            if any(left <= x < right and top <= y < bottom for left, top, right, bottom in protected):
                if (x, y) in points:
                    raise ValueError(('Cut overlaps original scenery', name, x, y))
                continue
            point = (name, x, y)
            blocked = any(playable(other) for other in neighbors(point))
            after[y * row['width'] + x] = reef if blocked else word
            if not blocked:
                scenery.add((x, y))
        for field in ('warp_events', 'coord_events', 'bg_events', 'object_events'):
            for event in source.maps[name][field]:
                if (event['x'], event['y']) in points | edge:
                    if field != 'object_events' or event.get('script') != TRAINERS.get(name, (None,))[0]:
                        raise ValueError(('Unexpected event on the coastal cut', name, field, event))
        row['water_runs'] = _runs(water - points)
        row['decorative_water_runs'] = _runs(scenery)
        if not row['water_runs']:
            row['scenery_only'] = True
        layer.stage(layout['blockdata_filepath'], struct.pack('<' + 'H' * len(after), *after))
        changed[name] = dict(cut=len(points), changed_words=sum(a != b for a, b in zip(before, after, strict=True)))

    for name, (script, dest, x, y) in TRAINERS.items():
        old, new = deepcopy(source.maps[name]), deepcopy(source.maps[dest])
        event, = old['object_events']
        if event['script'] != script or (name, event['x'], event['y']) not in cut or new['object_events']:
            raise ValueError(('Unexpected swimmer identity or occupied destination', name, dest))
        direction = event['movement_type'].removeprefix('MOVEMENT_TYPE_FACE_').lower()
        dx, dy = CARDINAL[direction]
        for step in range(int(event['trainer_sight_or_berry_tree_id']) + 1):
            target = (x + step*dx, y + step*dy)
            if target not in chunk_water(rows[dest]) or not source.water(dest, *target):
                raise ValueError(('Swimmer lacks a surviving sight line', dest, target))
        event.update(x=x, y=y)
        new['object_events'].append(old['object_events'].pop())
        for n, data in [(name,old), (dest,new)]:
            layer.stage(f'data/maps/{n}/map.json', json.dumps(data, indent=2)+'\n')

    plan['route_pixels'] = [p for p in plan['route_pixels'] if tuple(p) not in CUT]
    layer.stage(HEADER, render(plan, source.identities)[0])
    source.assert_unchanged()
    return layer.finish(parent=PARENT, removed_pixels=sorted(CUT), maps=changed, art_sha256=hashes)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='Private working copy of the approved atlas source')
    marker = stage(parser.parse_args().source)
    print(sum(r['cut'] for r in marker['maps'].values()), 'retired Surf positions')
