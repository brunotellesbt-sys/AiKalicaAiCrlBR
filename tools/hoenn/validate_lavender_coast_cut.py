"""Check the compiled coastal layouts and play the Lavender port entrances."""
import argparse
import json
from pathlib import Path

from atlas_surf_route_borders import _neighbor
from atlas_surf_source import Source
from prepare_lavender_coast_cut import LAYER
from validate_atlas_approved_routes import capture_atlas
from validate_atlas_route_pruning_native import (
    DIRECTION_KEYS, bind_chart_and_blocks, bootstrap, close, place, sha, state,
)

BARRIERS = {
    'oeste': (('JourneyAtlasSea137', 4, 1), (0,-1)),
    'centro': (('JourneyAtlasScene021', 46, 3), (0,-1)),
    'leste': (('JourneyAtlasSea095', 25, 2), (-1,0)),
}
PORT = 'JourneyRoute12Shipyard'
ENTRANCES = {'norte': ((PORT, 2, 0), (0,-1)), 'sul': ((PORT, 30, 59), (0,1))}


def run(source, library, output):
    output.mkdir(parents=True, exist_ok=True)
    view = Source(source)
    marker = view.js('.journey-' + LAYER)
    ranges = bind_chart_and_blocks(view, list(marker['maps']) + [PORT, 'JourneyAtlasCoast07', 'JourneyAtlasCoast08'],
                                   marker['art_sha256'])
    names = {p[0] for p, _ in BARRIERS.values()} | {PORT, 'JourneyAtlasCoast07', 'JourneyAtlasCoast08'}
    ns = bootstrap(source, library, output, names)
    bumps, trips = {}, {}
    try:
        for label, (start, (dx, dy)) in BARRIERS.items():
            place(ns, start, 10, surfing=True)
            x, y = start[1]+dx, start[2]+dy
            word = view.word(start[0], x, y)
            assert word & 0xc00
            assert ns['native']('MapGridGetCollisionAt', x+7, y+7) == (word>>10)&3
            ns['step'](90, DIRECTION_KEYS[dx,dy])
            ns['step'](30)
            assert state(ns) == start and ns['player_state']()['surfing']
            ns['picture']('recife-' + label)
            bumps[label] = dict(start=start, target=[start[0],x,y], word=word, frames=90)
        for label, (start, (dx,dy)) in ENTRANCES.items():
            dest = _neighbor(view, *start, dx,dy)
            assert dest and dest[0] in ('JourneyAtlasCoast07', 'JourneyAtlasCoast08')
            place(ns, start, 10, surfing=True)
            for target in (dest, start):
                ns['walk'](target)
                assert state(ns) == target and ns['player_state']()['surfing']
            ns['picture']('porto-' + label)
            trips[label] = [start, dest, start]
        capture_atlas(ns)
    finally:
        close(ns)
    report = dict(rom_sha256=sha(source/'pokeemerald.gba'), elf_sha256=sha(source/'pokeemerald.elf'),
                  marker_sha256=sha(source/('.journey-'+LAYER)), compiled=ranges,
                  barriers=bumps, port_roundtrips=trips,
                  captures={f.name:sha(f) for f in sorted(output.glob('*.png'))})
    (output/'campo.json').write_text(json.dumps(report, indent=2)+'\n')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('source', 'library', 'output'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    run(args.source, args.library, args.output)
