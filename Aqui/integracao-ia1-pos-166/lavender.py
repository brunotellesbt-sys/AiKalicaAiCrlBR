"""Identify the #162 cut on the #161 + #160 cartridges for the migration and AREA teams."""
import argparse
from collections import Counter
import csv
import gzip
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools/hoenn'))
from atlas_surf_truth import ART_ARRAYS, decode_atlas, reference_blue_pixels
from prepare_atlas_route_pruning import edit_atlas
from prepare_lavender_coast_cut import CUT, TRAINERS, plan_cut

PACKS = ROOT/'mods/hoenn'
GEOMETRY = ROOT/'docs/design/atlas-surf-layout/native-chart-connected-review/source/geometry.json.gz'


def check(rom_path, edition):
    rom = rom_path.read_bytes()
    manifest = json.loads((PACKS/'atlas-reef-seams/validation.json').read_bytes())
    entry = manifest['campaign'][edition]
    digest = sha256(rom).hexdigest()
    if digest != entry['sha256']:
        raise ValueError('Expected the coastal build of the public campaign')
    approved = json.loads((PACKS/'atlas-approved-routes/validation.json').read_bytes())
    filename = f'Pokemon-Journey-Gen1-4-{edition}.gba'
    cartridge = (ROOT/'roms/atlas-ABE-HJK'/filename).read_bytes()
    assert sha256(cartridge).hexdigest() == approved['editions'][filename]['rom_sha256']
    # Resolve the live 1× load and redraw call sites of both screens.
    tile_loaders = (0x17a0b4, 0x17a48c, 0x17aa40, 0x17ae10)
    tiles = tuple(struct.unpack_from('<I', rom, at)[0] - 0x08000000 for at in tile_loaders)
    offsets = {'sWorldTiles': tiles, 'sWorldTilemap': (0x915cb8,0x9ea918),
               'sWorldPalette': (0x9048b4,0x9187f8), 'sWorldDetailPixels': (0x9098b4,0x9dabe8)}
    header = []
    for symbol in ART_ARRAYS:
        block = approved['builds']['4']['blocks'][symbol]
        start, size = block['offset'], block['size']
        data = cartridge[start:start+size]
        assert sha256(data).hexdigest() == block['sha256'] and all(rom[at:at+size] == data for at in offsets[symbol]), symbol
        order = '<H' if symbol in ('sWorldPalette', 'sWorldTilemap') else '<B'
        header.append(symbol + '[] = {' + ','.join(str(v) for v, in struct.iter_unpack(order, data)) + '}')
    header = '\n'.join(header)
    parent = decode_atlas(header)
    preview, hashes = edit_atlas(header, CUT)
    assert decode_atlas(preview).blue_pixels == reference_blue_pixels(PACKS/'lavender-coast-cut/mapa.png')
    plan = json.loads(gzip.decompress(GEOMETRY.read_bytes()))
    plan['route_pixels'] = sorted(parent.blue_pixels)
    cut = sorted(plan_cut(plan))
    rows = {r['name']:r for r in plan['chunks']}
    def pointer(offset):
        return struct.unpack_from('<I',rom,offset)[0] - 0x08000000
    def map_header(row):
        return pointer(pointer(0x1516b80 + entry['data_shift'] + 4*row['group_index']) + 4*row['number'])
    counts = Counter(name for name,_,_ in cut)
    assert len(cut) == 1836 and len(counts) == 19
    for name,x,y in cut:
        row = rows[name]
        layout = pointer(map_header(row))
        w,h = struct.unpack_from('<II',rom,layout)
        assert (w,h) == (row['width'],row['height']) and 0 <= x < w and 0 <= y < h
        assert struct.unpack_from('<H',rom,pointer(layout+12)+2*(w*y+x))[0] == 0x112b
    trainers = []
    for name,(script,dest,x,y) in TRAINERS.items():
        source = pointer(map_header(rows[name])+4)
        target = pointer(map_header(rows[dest])+4)
        assert rom[source] == 1 and (target < 0 or rom[target] == 0)
        actor = pointer(source+4)
        sx,sy = struct.unpack_from('<hh',rom,actor+4)
        assert (name,sx,sy) in cut and (dest,x,y) not in cut
        trainers.append(dict(script=script, origem=[name,sx,sy], destino_previsto=[dest,x,y]))
    return dict(rom_sha256=digest, pixels=len(CUT), atlas_previsto=hashes, mapas=dict(sorted(counts.items())),
                nadadores=trainers),cut


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('edition',choices=['Normal','Hard'])
    parser.add_argument('rom',type=Path)
    parser.add_argument('report',type=Path)
    parser.add_argument('--coordenadas',type=Path)
    args = parser.parse_args()
    report,cut = check(args.rom,args.edition)
    args.report.write_text(json.dumps(report,indent=2)+'\n')
    if args.coordenadas:
        with args.coordenadas.open('w',newline='') as stream:
            writer = csv.writer(stream,delimiter='\t',lineterminator='\n')
            writer.writerow(['mapa','x','y'])
            writer.writerows(cut)
