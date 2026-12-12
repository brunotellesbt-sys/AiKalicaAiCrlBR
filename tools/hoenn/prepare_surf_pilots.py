"""Three Gen 1–4 Surf pilots on a private copy of the v11 Lavender source."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import re

from atlas_surf_background import HEADER, parsed, render
from atlas_surf_ecology import DEX_ROW
from atlas_surf_geometry import chunk_water
from atlas_surf_overlay import OverlaySource
from atlas_surf_route_borders import _neighbor, _runs
from atlas_surf_source import CARDINAL, Source
from atlas_surf_truth import decode_atlas
from candidate_layer import Layer
from prepare_atlas_approved_routes import BEFORE_FRONTIER, FRONTIER, LAYER as ATLAS
from prepare_atlas_route_pruning import ART, edit_atlas, stage_terrain
from prepare_lavender_coast_cut import CUT, LAYER as COAST, plan_cut
from prepare_lavender_save_migration import CURRENT, LAYER as PARENT, once

LAYER = 'surf-pilots'
PILOTS = {
    'paralela': {(121, 60), (122, 60)},
    'largo': {(x, 74) for x in range(103, 109)},
    'recife': {(176, 99)},
}
# Local rescue coordinates in the surviving lanes. Preserve swimmer sight lines.
TARGETS = {
    'paralela': ('JourneyAtlasSea124', 12, 2),
    'largo': ('JourneyAtlasSea243', 20, 4),
    'recife': ('JourneyAtlasSea469', 4, 4),
}
AREAS = {
    'paralela': {'Sea124': 12, 'Sea144': 120},
    'largo': {'Sea237': 54, 'Sea243': 240, 'Sea244': 66},
    'recife': {'Sea419': 30, 'Sea465': 12, 'Sea469': 6},
}


def grouped(points):
    result = defaultdict(set)
    for name, x, y in points:
        result[name].add((x, y))
    return result


def live_plan(source):
    # The last full physical plan predates Lavender. Reapply its exact delta
    # and retain the *current* decorative-water table, including the coves.
    plan = source.js('.journey-' + ATLAS)['geometry_plan']
    retired = grouped(plan_cut(plan))
    background = grouped(parsed(source))
    for row in plan['chunks']:
        name = row['name']
        row['water_runs'] = _runs(chunk_water(row) - retired[name])
        row['decorative_water_runs'] = _runs(background.pop(name, set()))
    if background:
        raise ValueError('Background water outside the registered Atlas')
    plan['route_pixels'] = [p for p in plan['route_pixels'] if tuple(p) not in CUT]
    return plan


def check_exits(source, view, cut):
    """Every surviving neighbor of a cut must reach its target and vice versa."""
    old, new = parsed(source), parsed(view)
    if not old <= new:
        raise ValueError('Reopened historical scenery')
    points = grouped(cut)
    counts = Counter(n for n, x, y in cut)
    if counts != {'JourneyAtlas'+n: size for area in AREAS.values() for n, size in area.items()}:
        raise ValueError(('Unexpected pilot footprint', counts))
    spans = []
    exits = {}
    for case, area in AREAS.items():
        target = TARGETS[case]
        maps = {'JourneyAtlas'+n for n in area}
        water = set()
        for n in sorted(maps):
            layout = source.layout(n)
            for y in range(layout['height']):
                for x in range(layout['width']):
                    p = n, x, y
                    playable = p not in old and not source.word(*p) & 0xc00
                    if (p not in new and not view.word(*p) & 0xc00) != (playable and p not in cut):
                        raise ValueError(('Unreviewed change to playable ground', p))
                    if playable and p not in cut and view.water(*p):
                        water.add(p)
            for y, left, end in _runs(points[n]):
                spans.append((n, y, left, end, target))
            for actor in source.maps[n]['object_events']:
                dx, dy = CARDINAL[actor['movement_type'].removeprefix('MOVEMENT_TYPE_FACE_').lower()]
                for step in range(int(actor['trainer_sight_or_berry_tree_id'])+1):
                    p = n, actor['x'] + step*dx, actor['y'] + step*dy
                    if p not in water or p == target:
                        raise ValueError(('Swimmer or sight line compromised', p))
                water.remove((n, actor['x'], actor['y']))
        if target not in water or view.word(*target) >> 12 != 1:
            raise ValueError(('Unsafe arrival', target))
        queue = [target]
        seen = {target}
        for p in queue:
            for dx, dy in CARDINAL.values():
                other = _neighbor(view, *p, dx, dy)
                if other in water and other not in seen and _neighbor(view, *other, -dx, -dy) == p:
                    queue.append(other)
                    seen.add(other)
        rim = set()
        for p in cut:
            if p[0] not in maps:
                continue
            for dx, dy in CARDINAL.values():
                other = _neighbor(source, *p, dx, dy)
                if other and other not in cut and other not in old and not source.word(*other) & 0xc00:
                    if other not in seen or not view.word(*p) & 0xc00:
                        raise ValueError(('Lost exit or open reef', p, other))
                    rim.add(other)
        if not rim:
            raise ValueError(('Missing boundary', case))
        exits[case] = len(rim)
    return spans, exits


def migrate(source, spans):
    """Extend the compact save table. A v11 save must bypass all older fixes."""
    text = source.read('src/load_save.c').decode()
    def table(name):
        return text.split(name + '[] = {\n', 1)[1].split('};', 1)[0]

    targets, rows = table('sLavenderTargets'), table('sLavenderRows')
    prior = re.findall(r'\{(\d+), (\d+), (\d+), (\d+), (\d+), (\d+), (\d+)\}', table('sJourneyPrunedRouteMoves'))
    occupied = {tuple(map(int, r[3:6])) for r in prior}
    occupied.update(tuple(map(int, r)) for r in re.findall(r'\{(\d+), (\d+), (\d+)\}', targets))
    first = len(rows.splitlines())
    offset = len(targets.splitlines())
    if (len(prior), offset, first) != (1585, 6, 221):
        raise ValueError('Unexpected predecessor rescue table')
    dests = sorted(set(TARGETS.values()))
    extra = ''.join(f'    {{{source.identities[n]}, {x}, {y}}},\n' for n, x, y in dests)
    intervals = []
    for name, y, left, end, target in spans:
        mid = source.identities[name]
        if (not (0 <= left < end <= 255 and 0 <= y <= 255)
                or any((mid, x, y) in occupied for x in range(left, end))):
            raise ValueError(('Unsafe rescue interval', name, y, left, end))
        intervals.append(f'    {{{mid}, {y}, {left}, {end}, {offset+dests.index(target)}}},\n')
    text = once(text, targets, targets + extra)
    text = once(text, rows, rows + ''.join(intervals))
    # Pass version instead of a precomputed index to both direct and warp lookups.
    index = '    u32 first = version >= 10 ? ARRAY_COUNT(sJourneyPrunedRouteMoves) : (version < 9 ? 0 : 877);'
    text = once(text, index+'\n', '')
    text = once(text, 'JourneyPrunedRouteMove(u32 first,', 'JourneyPrunedRouteMove(u16 version,')
    for arg in ('warp', 'location'):
        text = once(text, f'JourneyPrunedRouteMove(first, {arg}->', f'JourneyPrunedRouteMove(version, {arg}->')
    loop = '    for (i = 0; i < ARRAY_COUNT(sLavenderRows); i++)'
    text = once(text, loop, index + '\n' + loop.replace('i = 0', f'i = version < 11 ? 0 : {first}'))
    text = once(text, 'else if ((version < 9 && map == 23834)', 'else if (version < 11 && ((version < 9 && map == 23834)')
    text = once(text, '|| map == MAP_JOURNEYATLASSEA137)', '|| map == MAP_JOURNEYATLASSEA137))')
    return text.replace('sLavenderRows', 'sCoastalRows').replace('sLavenderTargets', 'sCoastalTargets')


def stage_area_pages(layer, source):
    """Expose the 99th eligible location without allocating additional sprites."""
    path = 'src/journey_world_dex.c'
    text = source.read(path).decode()
    hooks = Path(__file__).with_name('surf_pilots_area.inc').read_text()
    task = 'static void Task_WorldDex(u8 id)'
    members = '    u8 *zoomTiles;'
    # The original two-tile caption clipped the second line. Use the same
    # three tiles as the habitat hints overlay, ending at scanline 159.
    text = once(text, '.tilemapTop=18,.width=28,.height=2', '.tilemapTop=17,.width=28,.height=3')
    text = once(text, 'FONT_SMALL,0,8,0,0,sCaptionColors,0,origin',
                'FONT_SMALL,0,10,0,0,sCaptionColors,0,origin')
    text = once(text, members, members+'\n    u16 page, pages;')
    text = once(text, task, hooks+'\n'+task)
    begin = text.index('        if(JourneyWorldDexLocationCount(sWorldDex->species))')
    end = text.index('        sWorldDex->caption=AddWindow', begin)
    text = once(text, text[begin:end], '''        u32 count = JourneyWorldDexLocationCount(sWorldDex->species);
        if (count)
        {
            LoadSpriteSheet(&sMarkerSheet);
            LoadSpritePalette(&sMarkerPalette);
            if (gJourneyBuildRules.maxNational == 493)
                sWorldDex->pages = (count + ARRAY_COUNT(sWorldDex->sprites) - 1) / ARRAY_COUNT(sWorldDex->sprites);
            WorldDexLoadPage(0);
        }
''')
    display = '        ShowBg(3);SetGpuRegBits(REG_OFFSET_DISPCNT,DISPCNT_OBJ_ON);'
    text = once(text, display, '        WorldDexPageCaption();\n'+display)
    move = '        if(sWorldDex->zoom && sWorldDex->count && (JOY_NEW(DPAD_UP) || JOY_NEW(DPAD_DOWN)))'
    text = once(text, move, '''        if (sWorldDex->pages > 1 && (JOY_NEW(DPAD_UP) || JOY_NEW(DPAD_DOWN)))
        {
            WorldDexMove(JOY_NEW(DPAD_UP));
            return;
        }
''' + move)
    layer.stage(path, text)


def stage_area(layer, source, view, plan, removed):
    """Keep both Gen 1–4 AREA markers on the surviving lane in the same habitat."""
    name = 'JourneyAtlasSea465'
    chunk, = [r for r in plan['chunks'] if r['name'] == name]
    ox, oy = chunk['origin']
    background = parsed(view)
    water = {(x, y) for y in range(chunk['height']) for x in range(chunk['width'])
             if (name, x, y) not in background and view.water(name, x, y)
             and not view.word(name, x, y) & 0xc00}
    pixel, = {((ox+x)//8, (oy+y)//8) for x, y in water}
    if len(water) != 12 or pixel != (178, 99) or pixel not in set(map(tuple, plan['route_pixels'])):
        raise ValueError('Unexpected surviving channel in Sea465')
    path = 'src/data/journey_world_dex_locations.h'
    header = source.read(path).decode()
    entries = DEX_ROW.findall(header)
    changed = []
    for row in entries:
        species, map_id, x, y, fixed, cap = row
        if cap not in ('0', '4') or (int(x), int(y)) not in removed:
            continue
        if row[1:] != ('MAP_JOURNEYATLASSEA465', '176', '99', '0', '4'):
            raise ValueError(('Unreviewed AREA entry', row))
        if any(r[0] == species and r[2:4] == ('178', '99') and r[5] in ('0', '4') for r in entries):
            raise ValueError(('Duplicate AREA marker', species))
        old = '{' + ','.join(row) + '}'
        new = '{' + ','.join((species, map_id, *map(str, pixel), fixed, cap)) + '}'
        header = once(header, old, new)
        changed.append(species)
    if sorted(changed) != ['SPECIES_FINNEON', 'SPECIES_LUMINEON']:
        raise ValueError(('Unexpected Sea465 markers', changed))
    layer.stage(path, header)
    stage_area_pages(layer, source)
    return dict(map=name, species=changed, before=[176, 99], after=list(pixel), water=len(water))


def check_prepared_area(source, marker):
    # A private geometry-only pilot used the same layer name before AREA was audited.
    required = {'src/journey_world_dex.c', 'src/data/journey_world_dex_locations.h'}
    if not required.issubset(marker['prepared_sha256']) or marker.get('area', {}).get('after') != [178, 99]:
        raise ValueError('Pilot predates the Sea465 AREA correction. Start from a fresh v11 copy.')
    hooks = Path(__file__).with_name('surf_pilots_area.inc').read_bytes()
    if hooks not in source.read('src/journey_world_dex.c'):
        raise ValueError('Changed AREA paging. Start from a fresh v11 copy.')


def stage(directory):
    source = Source(directory)
    layer = Layer(directory, LAYER, [*BEFORE_FRONTIER, FRONTIER, ATLAS, COAST, PARENT])
    if existing := layer.existing():
        check_prepared_area(source, existing)
        return existing
    parent = source.js('.journey-' + PARENT)
    if parent['geometry_version'] != 11 or parent['parent'] != COAST:
        raise ValueError('Expected the v11 Lavender migration')
    for name, digest in parent['prepared_sha256'].items():
        if sha256(source.read(name)).hexdigest() != digest:
            raise ValueError(('Changed v11 source', name))
    metadata = source.js('.journey-atlas-surf-layout')
    plan = metadata['geometry_plan'] = live_plan(source)
    art = source.read(ART).decode()
    if decode_atlas(art).array_sha256 != source.js('.journey-' + COAST)['art_sha256']:
        raise ValueError('Changed Lavender chart')
    removed = set.union(*PILOTS.values())
    header, hashes = edit_atlas(art, removed)
    layer.stage(ART, header)
    cut, _, dry = stage_terrain(layer, source, metadata, removed)
    if dry:
        raise ValueError('Unexpected shore on the pilots')
    layer.stage(HEADER, render(plan, source.identities)[0])
    view = OverlaySource(layer)
    spans, exits = check_exits(source, view, cut)
    area = stage_area(layer, source, view, plan, removed)
    view.assert_unchanged()
    layer.stage('src/load_save.c', migrate(source, spans))
    path = 'include/constants/vars.h'
    layer.stage(path, once(source.read(path).decode(), CURRENT+'           11', CURRENT+'           12'))
    source.assert_unchanged()
    return layer.finish(parent=PARENT, geometry_version=12, art_sha256=hashes,
                        area=area, boundaries=exits, intervals=len(spans), **metadata['route_pruning'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    print(stage(parser.parse_args().source)['boundaries'])
