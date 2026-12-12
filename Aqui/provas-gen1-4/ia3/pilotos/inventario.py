"""Triage chart ends and contiguous double lanes against the actual v12 map grids."""
import argparse
from collections import Counter
import csv
from pathlib import Path

from atlas_surf_geometry import rasterize
from prepare_surf_pilots import ART, CARDINAL, LAYER, PILOTS, Source, decode_atlas, live_plan


def neighbors(p):
    return {(p[0]+dx, p[1]+dy) for dx, dy in CARDINAL.values()}


def groups(ink):
    """One connected set of 2x2 windows is one wide area, irrespective of direction."""
    offsets = ((0, 0), (1, 0), (0, 1), (1, 1))
    squares = {(x, y) for x, y in ink if all((x+i, y+j) in ink for i, j in offsets)}
    while squares:
        component = [min(squares)]
        squares.remove(component[0])
        for corner in component:
            more = neighbors(corner) & squares
            component.extend(sorted(more))
            squares -= more
        yield 'faixas', {(x+i, y+j) for x, y in component for i, j in offsets}
    for p in sorted(ink):
        if len(neighbors(p) & ink) <= 1:
            yield 'ponta', {p}


def inspect(source):
    marker = source.js('.journey-'+LAYER)
    truth = decode_atlas(source.read(ART).decode())
    if truth.array_sha256 != marker['art_sha256']:
        raise ValueError('Expected the compiled pilots chart')
    plan = live_plan(source)
    ink = truth.blue_pixels
    physical = set(map(tuple, plan['route_pixels'])) - set.union(*PILOTS.values())
    route = rasterize(physical)
    chunks = plan['chunks']

    def inspect_group(kind, pixels):
        # Include the joining strips (one tile past each Atlas square).
        window = {(8*x+i, 8*y+j) for x, y in pixels for i in range(-1, 9) for j in range(-1, 9)}
        focus = window & route
        shown = sorted(pixels)
        used, features, connections = set(), set(), set()
        if pixels - physical:
            features.add('arte fora da malha gerada')
        if kind == 'ponta' and any(neighbors(p) & (physical-ink) for p in pixels):
            features.add('continuação sob a arte')
        for r in plan['native_regions']:
            x0, y0, x1, y1 = r['global_rect']
            if any(x0 <= x < x1 and y0 <= y < y1 for x, y in window):
                features.add(r['native_map'])
        for r in chunks:
            n = r['name']
            ox, oy = r['origin']
            if not any(ox-9 <= 8*x < ox+r['width']+1 and oy-9 <= 8*y < oy+r['height']+1
                       for x, y in pixels):
                continue
            local = {(x-ox, y-oy) for x, y in window if ox <= x < ox+r['width'] and oy <= y < oy+r['height']}
            if not local:
                continue
            used.add(n.removeprefix('JourneyAtlas'))
            if r['kind'] != 'ordinary':
                features.add(r['kind'])
            m = source.maps[n]
            for event_type in ('object_events', 'warp_events', 'coord_events', 'bg_events'):
                for event in m[event_type]:
                    x, y = event['x'], event['y']
                    cells = {(x, y)}
                    direction = event.get('movement_type', '').removeprefix('MOVEMENT_TYPE_FACE_').lower()
                    if event.get('trainer_type') == 'TRAINER_TYPE_NORMAL' and direction in CARDINAL:
                        dx, dy = CARDINAL[direction]
                        cells.update((x+i*dx, y+i*dy) for i in range(1, 1+int(event['trainer_sight_or_berry_tree_id'])))
                    if cells & local:
                        features.add(event.get('dest_map') or event.get('script') or event_type)
            for x, y in local:
                if not source.word(n, x, y) & 0xc00 and not source.water(n, x, y):
                    features.add('piso sem Surf')
        for p in pixels:
            connections.update((neighbors(p) & physical)-pixels)
        if kind == 'ponta' and len(connections) > 1:
            features.add('junção')
        if features:
            action = 'preservar'
        else:
            action = 'revisar em campo'
        return [kind, ' '.join(f'{x},{y}' for x, y in shown), len(focus), len(connections),
                ' '.join(sorted(used)), ' | '.join(sorted(features)), action]

    for kind, pixels in groups(ink):
        yield inspect_group(kind, pixels)
    source.assert_unchanged()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    records = list(inspect(Source(args.source)))
    with args.output.open('w') as stream:
        writer = csv.writer(stream, delimiter='\t', lineterminator='\n')
        writer.writerow(['tipo', 'pixels', 'casas_na_janela', 'vizinhos_externos', 'mapas', 'usos', 'triagem'])
        writer.writerows(records)
    print(Counter((r[0], r[-1]) for r in records))
