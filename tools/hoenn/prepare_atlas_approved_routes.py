"""Apply the approved lane removal to either published campaign source."""
import argparse
from collections import deque
import json
from pathlib import Path
import re
import struct

from atlas_surf_background import HEADER, cells, render
from atlas_surf_route_borders import _runs, _native_core_rectangles
from atlas_surf_geometry import chunk_water
from atlas_surf_overlay import OverlaySource
from atlas_surf_source import Source
from atlas_surf_truth import decode_atlas
from badge_story_layer import read
from candidate_layer import Layer
from prepare_atlas_route_pruning import ART, PROJECTION_MARKER_SHA, edit_atlas, stage_dex, stage_terrain
from prepare_atlas_surf_redesign import source_audit
from prepare_pwt_arena_positions import LAYER as ARENA, PRIOR as BEFORE_ARENA
from prepare_phione_frontier import LAYER as FRONTIER, PRIOR as BEFORE_FRONTIER

LAYER = 'atlas-approved-routes'
A = {(x, 57) for x in range(110, 117)} | {(116, 58)}
B = {(185, 81), (185, 82), (186, 82)}
# The turquoise junction on the original E/F selection leads south to the island.
E = {(161, 64), (162, 64), (163, 64)}
REMOVED = A | B | E


def connect_south_shore(layer, source, metadata):
    """Open the two facing reef rows between A's surviving route and its island."""
    name = 'JourneyAtlasScene015'
    row, = [r for r in metadata['geometry_plan']['chunks'] if r['name'] == name]
    donor, = [r for r in metadata['geometry']['chunks'] if r['map'] == name]
    assert row['origin'] == [902, 439] and donor['donor_banks'] == [
        source.layout(name)[k] for k in ('primary_tileset', 'secondary_tileset')]
    path = source.layout(name)['blockdata_filepath']
    words = list(struct.unpack('<' + 'H' * (row['width'] * row['height']), layer.outputs[path]))
    water = chunk_water(row)
    gap = {(x, y) for x in range(19, 22) for y in (32, 33)}
    protected = _native_core_rectangles(source, row)
    for x, y in gap:
        assert not any(a <= x < c and b <= y < d for a, b, c, d in protected)
        assert not any((e['x'], e['y']) == (x,y) for field in
                       ('object_events','bg_events','warp_events','coord_events')
                       for e in source.maps[name].get(field) or [])
        index = row['width'] * y + x
        assert words[index] == donor['reef_word'] and (x, y) not in water | cells(row)
        words[index] = donor['water_word']
    for x in range(19, 22):
        assert all((x, y) in water for y in (31, 34))
    row['water_runs'] = _runs(water | gap)
    layer.stage(path, struct.pack('<' + 'H' * len(words), *words))
    metadata['route_pruning']['changed_words_by_map'][name] = sum(
        a != b for a, b in zip(words, source.words(name), strict=True))
    metadata['route_pruning']['island_access'] = sorted(gap)


def migrate(layer, source, view, cut, adjacent, plan):
    """Find the nearest still-active exits along the old route, including across maps."""
    chunks = {r['name']: chunk_water(r) for r in plan['chunks']}
    queue = deque()
    targets = {}
    for point in sorted(cut):
        for other in adjacent(point):
            if other is None or other in cut:
                continue
            name, x, y = other
            if ((x, y) in chunks.get(name, ()) and view.water(*other)
                    and view.word(*other) >> 12 == 1
                    and not any((e['x'], e['y']) == (x, y) for e in source.maps[name]['object_events'])):
                targets[point] = other
                queue.append(point)
                break
    while queue:
        point = queue.popleft()
        for other in adjacent(point):
            if other in cut and other not in targets:
                targets[other] = targets[point]
                queue.append(other)
    if targets.keys() != cut:
        raise ValueError('Cut contains an old save position with no reachable Surf exit')
    moves = [[*point, *dest] for point, dest in sorted(targets.items())]
    path = 'src/load_save.c'
    layer.stage(path, migration_source(read(layer, path).decode(), moves, source.identities))
    return moves


def migration_source(text, moves, identities):
    """Append the approved rescues and share version 9's original save routine."""
    start = text.index('sJourneyPrunedRouteMoves[] = {')
    end = text.index('\n};', start)
    originals = re.findall(r'^    \{(\d+), (\d+), (\d+), \d+, \d+, \d+, \d+\},$', text[start:end], re.M)
    old_points = {tuple(map(int, row)) for row in originals}
    old_destinations = {tuple(map(int, row)) for row in re.findall(
        r'^    \{\d+, \d+, \d+, (\d+), (\d+), (\d+), \d+\},$', text[start:end], re.M)}
    if old_destinations & {(identities[name], x, y) for name, x, y, *_ in moves}:
        raise ValueError('A historical rescue would strand the player inside the newly closed lane')
    rows = []
    for name, x, y, dest, tx, ty in moves:
        key = (identities[name], x, y)
        if key in old_points:
            raise ValueError(('Save move overlaps the previous migration', key))
        rows.append(f'    {{{key[0]}, {x}, {y}, {identities[dest]}, {tx}, {ty}, 1}},')
    if len(old_points) != len(originals) or len(originals) != text[start:end].count('},'):
        raise ValueError('Unrecognized version 9 migration table')
    text = text[:end] + '\n' + '\n'.join(rows) + text[end:]
    start = text.index('static bool32 JourneyPrunedRouteMove(')
    end = text.index('void CopyPartyAndObjectsFromSave(', start)
    section = text[start:end]
    replacements = [
        ('u8 group, u8 num, s16 x, s16 y,', 'u32 first, u8 group, u8 num, s16 x, s16 y,'),
        ('for (i = 0; i < ARRAY_COUNT(sJourneyPrunedRouteMoves)', 'for (i = first; i < ARRAY_COUNT(sJourneyPrunedRouteMoves)'),
        ('    if (VarGet(VAR_JOURNEY_SEVII_GEOMETRY_VERSION) >= 9)',
         f'    u16 version = VarGet(VAR_JOURNEY_SEVII_GEOMETRY_VERSION);\n    u32 first = version < 9 ? 0 : {len(originals)};\n\n    if (version >= 10)'),
        ('JourneyPrunedRouteMove(warp->', 'JourneyPrunedRouteMove(first, warp->'),
        ('JourneyPrunedRouteMove(location->', 'JourneyPrunedRouteMove(first, location->'),
        ('else if ((((u16)', 'else if (version < 9 && (((u16)'),
        ('VarSet(VAR_JOURNEY_SEVII_GEOMETRY_VERSION, 9);', 'VarSet(VAR_JOURNEY_SEVII_GEOMETRY_VERSION, 10);')]
    for before, after in replacements:
        if section.count(before) != 1:
            raise ValueError(('Unexpected save migration', before))
        section = section.replace(before, after)
    return text[:start] + section + text[end:]


def prepare(source_dir, inventory_source):
    source = Source(source_dir)
    parent = FRONTIER if (source_dir / ('.journey-' + FRONTIER)).is_file() else ARENA
    layers = BEFORE_FRONTIER if parent == FRONTIER else BEFORE_ARENA
    layer = Layer(source_dir, LAYER, [*layers, parent])
    layer.expected[".journey-coastal-world-map"] = PROJECTION_MARKER_SHA
    if existing := layer.existing():
        return existing
    current = json.loads(source.read('.journey-atlas-route-pruning'))
    metadata = json.loads(source.read('.journey-atlas-surf-layout'))
    metadata.update(geometry_plan=current['geometry_plan'], migration=current['migration'])
    art = read(layer, ART).decode()
    if decode_atlas(art).array_sha256 != current['art_sha256']:
        raise ValueError('Unexpected parent atlas')
    removed = REMOVED
    chart, hashes = edit_atlas(art, removed)
    cut, adjacent, dry = stage_terrain(layer, source, metadata, removed)
    if dry:
        raise ValueError('Unexpected dry terrain inside the cut')
    connect_south_shore(layer, source, metadata)
    plan = metadata['geometry_plan']
    layer.stage(ART, chart)
    layer.stage(HEADER, render(plan, source.identities)[0])
    moves = migrate(layer, source, OverlaySource(layer), cut, adjacent, plan)
    view, _, graph, _ = source_audit(layer, metadata, inventory_source=inventory_source)
    for *_, dest, tx, ty in moves:
        if graph.component([dest, tx, ty], 1) != graph.ocean_component:
            raise ValueError(('Unreachable save rescue', dest, tx, ty))
    stage_dex(layer, view, graph, metadata, None)
    source.assert_unchanged()
    return layer.finish(parent=parent, geometry_plan=plan, art_sha256=hashes,
                        route_pruning=metadata['route_pruning'], save_moves=moves, geometry_version=10)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--inventory-source', type=Path, required=True)
    args = parser.parse_args()
    print(prepare(args.source, args.inventory_source)['route_pruning'])
