"""Compose full neighboring source layouts, preserving global tile positions."""
import argparse
from pathlib import Path

from PIL import Image

from atlas_surf_source import Source
from render_sea_maps import MapRenderer

GROUPS = {
    'paralela': ['Scene015', 'Sea120', 'Sea123', 'Sea124', 'Sea125', 'Sea143',
                 'Sea144', 'Sea145', 'Sea146', 'Sea150'],
    'largo': ['Sea237', 'Sea243', 'Sea244', 'Sea245', 'Sea225'],
    'recife': ['Sea419', 'Sea465', 'Sea469', 'Sea435', 'Scene071', 'Sea409', 'Sea493'],
}


def render(root, output):
    output.mkdir(parents=True, exist_ok=True)
    view, renderer = Source(root), MapRenderer(root)
    plan = view.js('.journey-atlas-approved-routes')['geometry_plan']
    rows = {row['name']: row for row in plan['chunks']}
    for label, items in GROUPS.items():
        names = ['JourneyAtlas'+name for name in items]
        left, top = [min(rows[n]['origin'][i] for n in names) for i in range(2)]
        right, bottom = [max(rows[n]['origin'][i]+rows[n][key] for n in names)
                         for i, key in enumerate(('width', 'height'))]
        image = Image.new('RGB', ((right-left)*16, (bottom-top)*16), (28, 37, 48))
        for name in names:
            tilemap, _ = renderer.render(name)
            x, y = rows[name]['origin']
            image.paste(tilemap, ((x-left)*16, (y-top)*16))
        image.save(output/(label+'.png'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('output', type=Path)
    render(**vars(parser.parse_args()))
