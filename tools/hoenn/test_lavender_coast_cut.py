import json
from pathlib import Path
import struct
import unittest

from PIL import Image

from atlas_surf_truth import ART_ARRAYS, array_values, decode_atlas
from prepare_atlas_route_pruning import edit_atlas
from prepare_lavender_coast_cut import CUT, plan_cut
from verify_atlas_approved_routes import DIRECTORY, DOWNLOADS, ROOT

FOLDER = ROOT / 'mods/hoenn/lavender-coast-cut'


class LavenderCoast(unittest.TestCase):
    def test_full_chart_and_zoom_on_the_five_parent_roms(self):
        manifest = json.loads((DIRECTORY / 'validation.json').read_text())
        rows = {54: {81, *range(87, 95)}, 55: set(range(81, 95))}
        rows.update({y: {74, 75, 81} for y in range(56, 60)})
        expected = {(x, y) for y, xs in rows.items() for x in xs}
        self.assertEqual(CUT, expected)
        with Image.open(FOLDER / 'mapa.png') as candidate:
            for name in manifest['editions']:
                with self.subTest(name=name):
                    blocks = manifest['builds']['4' if 'Gen1-4' in name else '9']['blocks']
                    header = []
                    with (DOWNLOADS / name).open('rb') as rom:
                        for symbol in ART_ARRAYS:
                            bank = blocks[symbol]
                            rom.seek(bank['offset'])
                            fmt = '<H' if symbol in ('sWorldTilemap','sWorldPalette') else 'B'
                            values = [str(v) for v, in struct.iter_unpack(fmt, rom.read(bank['size']))]
                            header.append(symbol+'[] = {'+','.join(values)+'}')
                    old = '\n'.join(header)
                    new, _ = edit_atlas(old, CUT)
                    before, after = decode_atlas(old), decode_atlas(new)
                    self.assertEqual(before.blue_pixels - after.blue_pixels, expected)
                    palette = [tuple(((v >> shift) & 31)*255//31 for shift in (0,5,10)) for v in after.palette]
                    im = Image.new('RGB', (after.width, after.height))
                    im.putdata([palette[v] for v in after.indices])
                    self.assertEqual(im.resize(candidate.size, Image.Resampling.NEAREST).tobytes(), candidate.tobytes())
                    detail = bytearray(array_values(old, 'sWorldDetailPixels'))
                    for x, y in expected:
                        for dy in (0, 1):
                            i = (2*y+dy)*before.width+x
                            hi, lo = divmod(detail[i], 16)
                            detail[i] = 16*(1 if hi == 2 else hi) + (1 if lo == 2 else lo)
                    self.assertEqual(bytes(detail), bytes(array_values(new, 'sWorldDetailPixels')))

    def test_unowned_physical_cut_cannot_be_staged(self):
        with self.assertRaisesRegex(ValueError, 'Missing physical map'):
            plan_cut(dict(route_pixels=list(CUT), scale=8, corridor_width=6, chunks=[]))
