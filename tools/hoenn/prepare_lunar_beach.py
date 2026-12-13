"""Register Moon-Dream Beach in a private copy of the Gen 1–4 Surf v12 source."""
import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import struct

import atlas_surf_physical as physical
import atlas_surf_runtime as runtime
from atlas_surf_geometry import rasterize
from atlas_surf_overlay import OverlaySource
from atlas_surf_source import Source
from atlas_surf_truth import decode_atlas
from candidate_layer import Layer
from lunar_island import island
from prepare_atlas_route_pruning import ART, edit_atlas
from prepare_surf_pilots import (ATLAS, BEFORE_FRONTIER, COAST, CURRENT, FRONTIER,
                                 LAYER as PARENT, PARENT as SAVES, once)

PRIOR = [*BEFORE_FRONTIER, FRONTIER, ATLAS, COAST, SAVES, PARENT]
LAYER = 'lunar-beach'
SEA, MOON = 'JourneyAtlasSea000', 'JourneyAtlasMoonBeach'
MID = 'MAP_JOURNEYATLASMOONBEACH'
ORIGIN, ENTRY = (761, 241), (34, 19)
WIDTH, HEIGHT = 53, 56
POINTS = {(96, 36), (97, 36), (97, 35), (98, 35), (99, 35), (99, 34), (99, 33)}
V12_MARKER = '94b0cae286f5a5ddba5384c242659c60f5f9556bf6bf9b3767f046bdb5fcb637'
PILOT = '32fa55ab62bae3fe128a44fc793ace182c1acf0d200deb0b719b7a91e745f4bb'


def terrain(blue, cave_word):
    # Subtract the *whole* old chart, including the retained port approach.
    if (96, 37) not in blue or POINTS & blue:
        raise ValueError('Expected the original Sea000 approach')
    delta = rasterize(blue | POINTS) - rasterize(blue)
    water = {(x - ORIGIN[0], y - ORIGIN[1]) for x, y in delta}
    if len(water) != 336 or min(y for x, y in water) != 24:
        raise ValueError('Unexpected channel footprint')
    water.update((x, 23) for x in range(32, 38))
    sand, rock = island(ENTRY, cave_word)
    land = {**sand, **rock}
    if land.keys() & water or (len(sand), len(rock)) != (161, 81):
        raise ValueError('Inconsistent beach contour')
    rim = {(x + dx, y + dy) for x, y in water for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
    grid = [land.get(p, 0x112B if p in water else 0x1643 if p in rim else 0x152B)
            for y in range(HEIGHT) for x in range(WIDTH) for p in [(x, y)]]
    raw = struct.pack(f'<{WIDTH * HEIGHT}H', *grid)
    if sha256(raw).hexdigest() != PILOT:
        raise ValueError('Terrain differs from the reviewed #207 beach')
    return raw


def register(layer, source, blue):
    def stage_json(path, data):
        layer.stage(path, json.dumps(data, indent=2) + '\n')

    groups = deepcopy(source.groups)
    group = groups['group_order'][96]
    if group != 'JourneyAtlasSeas6' or len(groups[group]) != 6 or MOON in source.maps:
        raise ValueError('Cannot append the beach at 96.6')
    groups[group].append(MOON)
    stage_json('data/maps/map_groups.json', groups)
    layouts = source.js('data/layouts/layouts.json')
    base = source.layout(SEA)
    new = dict(base, id='LAYOUT_JOURNEYATLASMOONBEACH', name=MOON + '_Layout',
               width=WIDTH, height=HEIGHT, border_filepath=f'data/layouts/{MOON}/border.bin',
               blockdata_filepath=f'data/layouts/{MOON}/map.bin')
    if new['id'] in source.layouts:
        raise ValueError('Beach layout already allocated')
    layouts['layouts'].append(new)
    stage_json('data/layouts/layouts.json', layouts)
    layer.stage(new['border_filepath'], source.read(base['border_filepath']))
    layer.stage(new['blockdata_filepath'], terrain(blue, lambda x, y: source.word('JourneyAtlasCave01', x, y)))

    port = deepcopy(source.maps[SEA])
    if port['connections'] != [dict(direction='down', map='MAP_JOURNEYATLASCOAST07', offset=1)]:
        raise ValueError('Changed approach to Lavender')
    port['connections'].append(dict(direction='up', map=MID, offset=-7))
    beach = dict(port, name=MOON, id=MID, layout=new['id'], object_events=[],
                 connections=[dict(direction='down', map=port['id'], offset=7)],
                 warp_events=[dict(x=ENTRY[0], y=ENTRY[1], elevation=3,
                                   dest_map='MAP_JOURNEYSANCTUARYECLIPSE', dest_warp_id='0')])
    stage_json(f'data/maps/{SEA}/map.json', port)
    stage_json(f'data/maps/{MOON}/map.json', beach)
    path = 'data/maps/JourneyAtlasSeas.inc'
    layer.stage(path, source.read(path).decode() + f'\n{MOON}_MapScripts::\n\t.byte 0\n')

    # Rebuild both indices from the same rectangle list. Only footprints are
    # consumed here. The v11/v12 terrain and rescue tables remain authoritative.
    plan = source.js('.journey-' + ATLAS)['geometry_plan']
    plan['chunks'].append(dict(name=MOON, group=group, number=6, origin=list(ORIGIN),
                               width=WIDTH, height=HEIGHT))
    plan = runtime.bind_groups(plan, groups)
    layer.stage(runtime.HEADER_PATH, runtime.render_runtime(plan)[0])
    view = OverlaySource(layer)
    layer.stage(physical.HEADER_PATH, physical.render_header(plan, layouts['layouts'], view.maps)[0])
    view.assert_unchanged()
    path = 'src/fieldmap.c'
    # Same sea bank as Sea000. Draw undefined diagonals without opening collision.
    last = '{24581,299,579},\n};'
    layer.stage(path, once(source.read(path).decode(), last, '{24581,299,579},\n{24582,299,579},\n};'))


def habitats(layer, source):
    path = 'src/journey_atlas_ecology.c'
    last = '    [MAP_NUM(MAP_JOURNEYATLASSEA527)] = MAP_JOURNEYSURFLINK01400 + 1,'
    alias = f'    [MAP_NUM({MID})] = MAP_JOURNEYROUTE12OUTERSEA + 1,'
    layer.stage(path, once(source.read(path).decode(), last, last + '\n' + alias))
    path = 'src/data/journey_world_dex_locations.h'
    dex = source.read(path).decode()
    for species in ('FINNEON', 'LUMINEON'):
        # Append to the last page, away from the Sea000 cursor at both zooms.
        row = '{SPECIES_' + species + ',MAP_THREE_ISLAND_BOND_BRIDGE,189,50,0,4},'
        new = '{SPECIES_' + species + ',' + MID + ',99,35,0,4},'
        dex = once(dex, row, row + '\n' + new)
    layer.stage(path, dex)


def migrate(text):
    hook = '    JourneyMigrateSeviiSaveGeometryVersion8();'
    return once(text, hook, '''    if (version == 12)
    {
        // Sea000 used to end in a reef. Discard only its cached border.
        if (location->mapGroup == MAP_GROUP(MAP_JOURNEYATLASSEA000)
            && location->mapNum == MAP_NUM(MAP_JOURNEYATLASSEA000))
            CpuFill16(0, gSaveBlock1Ptr->mapView, sizeof(gSaveBlock1Ptr->mapView));
        VarSet(VAR_JOURNEY_SEVII_GEOMETRY_VERSION, JOURNEY_SEVII_GEOMETRY_VERSION_CURRENT);
        return;
    }
''' + hook)


def stage(directory):
    source = Source(directory)
    layer = Layer(directory, LAYER, PRIOR)
    if sha256(source.read('.journey-' + PARENT)).hexdigest() != V12_MARKER:
        raise ValueError('Unrecognized Surf v12 marker')
    if existing := layer.existing():
        if (existing['parent'], existing['geometry_version'], existing['map']) != (PARENT, 13, [96, 6]):
            raise ValueError('Unexpected Moon-Dream Beach marker')
        return existing
    parent = source.js('.journey-' + PARENT)
    if parent['geometry_version'] != 12 or parent['parent'] != SAVES:
        raise ValueError('Expected v12 with the Lavender migration')
    for name, digest in parent['prepared_sha256'].items():
        if sha256(source.read(name)).hexdigest() != digest:
            raise ValueError(('Changed v12 input', name))
    art = source.read(ART).decode()
    before = decode_atlas(art)
    if before.array_sha256 != parent['art_sha256']:
        raise ValueError('Changed v12 chart')
    header, hashes = edit_atlas(art, set(), added=POINTS)
    line, = [s for s in header.splitlines() if 'MAP_GROUP(MAP_JOURNEYATLASSEA000)' in s]
    label = line.replace('MAP_JOURNEYATLASSEA000', MID).replace('96, 37', '99, 32')
    label = once(label, 'LAVENDER OUTER SEA', 'MOON-DREAM BEACH')
    layer.stage(ART, once(header, line, line + '\n' + label))
    register(layer, source, before.blue_pixels)
    habitats(layer, source)
    layer.stage('src/load_save.c', migrate(source.read('src/load_save.c').decode()))
    path = 'include/constants/vars.h'
    layer.stage(path, once(source.read(path).decode(), CURRENT+'           12', CURRENT+'           13'))
    source.assert_unchanged()
    return layer.finish(parent=PARENT, geometry_version=13, map=[96, 6], origin=list(ORIGIN),
                        water=342, sand=161, door=list(ENTRY), added=sorted(POINTS), art_sha256=hashes)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    print(stage(parser.parse_args().source)['art_sha256'])
