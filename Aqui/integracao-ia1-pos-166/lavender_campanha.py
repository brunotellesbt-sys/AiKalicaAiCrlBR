"""Port the #162 terrain, chart, scenery and swimmers to the two common campaigns."""
import argparse
import csv
import gzip
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'tools/hoenn'))
from atlas_surf_route_borders import _native_core_rectangles, _neighbor, _runs
from atlas_surf_source import CARDINAL
from atlas_surf_truth import ART_ARRAYS, array_values, decode_atlas, reference_blue_pixels
from prepare_atlas_route_pruning import edit_atlas
from prepare_lavender_coast_cut import COASTS, CUT, TRAINERS, plan_cut

BASE = 0x08000000
WATER, REEF = 0x112b, 0x1643
BACKGROUND, MOVES = 0x1ff2000, 0x1ff9000
GEOMETRY = ROOT / 'docs/design/atlas-surf-layout/native-chart-connected-review/source/geometry.json.gz'
REGISTRY = HERE.parent / 'provas-gen1-4/ia3/fechamento/registro.tsv'
APPROVED = ROOT / 'mods/hoenn/atlas-approved-routes/validation.json'
SCRIPTS = {'JourneyAtlasSwimmer5': 0x083f51ed, 'JourneyAtlasSwimmer86': 0x083f61bf,
           'JourneyAtlasSwimmer59': 0x083f5c79}
LOADERS = (0x17a0b4, 0x17a48c, 0x17aa40, 0x17ae10)


def u32(raw, at):
    return struct.unpack_from('<I', raw, at)[0]


def pointer(raw, at):
    return u32(raw, at) - BASE


class Fields:
    """Read map words and connections for the original #162 geography helpers."""
    def __init__(self, rom):
        self.rom = rom
        with REGISTRY.open() as stream:
            registry = list(csv.DictReader(stream, delimiter='\t'))
        self.names = {(int(r['grupo']), int(r['numero'])): r['mapa'] for r in registry}
        self.by_id = {name: name for name in self.names.values()}
        self.identity = {n: (g << 8) | i for (g, i), n in self.names.items()}
        self.headers, self.grids, self.layouts, self.maps = {}, {}, {}, {}
        directions = {1: 'down', 2: 'up', 3: 'left', 4: 'right', 5: 'dive', 6: 'emerge'}
        for (group, number), name in self.names.items():
            header = pointer(rom, pointer(rom, 0x1516c90 + 4 * group) + 4 * number)
            self.headers[name] = header
            layout = pointer(rom, header)
            w, h = struct.unpack_from('<II', rom, layout)
            self.grids[name] = pointer(rom, layout + 12)
            self.layouts[name] = dict(width=w, height=h)
            conn = pointer(rom, header + 12)
            links = []
            if conn >= 0:
                table = pointer(rom, conn + 4)
                for i in range(u32(rom, conn)):
                    direction, offset, g, n = struct.unpack_from('<IiBB', rom, table + 12 * i)
                    links.append(dict(direction=directions[direction], offset=offset, map=self.names[g, n]))
            self.maps[name] = dict(connections=links)

    def layout(self, name):
        return self.layouts[name]

    def cell_offset(self, name, x, y):
        layout = self.layout(name)
        assert 0 <= x < layout['width'] and 0 <= y < layout['height']
        return self.grids[name] + 2 * (layout['width'] * y + x)

    def word(self, name, x, y):
        return struct.unpack_from('<H', self.rom, self.cell_offset(name, x, y))[0]

    def neighbors(self, point):
        return [other for dx, dy in CARDINAL.values() if (other := _neighbor(self, *point, dx, dy))]


def update_chart(rom, output, approved):
    positions = {'sWorldTiles': (pointer(rom, LOADERS[0]),), 'sWorldTilemap': (0x915cb8, 0x9ea918),
                 'sWorldPalette': (0x9048b4, 0x9187f8), 'sWorldDetailPixels': (0x9098b4, 0x9dabe8)}
    header = []
    for name in ART_ARRAYS:
        row = approved[name]
        at = positions[name][0]
        block = rom[at:at + row['size']]
        assert sha256(block).hexdigest() == row['sha256']
        assert all(rom[p:p + len(block)] == block for p in positions[name])
        fmt = '<H' if name in ('sWorldPalette', 'sWorldTilemap') else '<B'
        header.append(name + '[] = {' + ','.join(str(v) for v, in struct.iter_unpack(fmt, block)) + '}')
    header = '\n'.join(header)
    new, hashes = edit_atlas(header, CUT)
    assert decode_atlas(new).blue_pixels == reference_blue_pixels(ROOT / 'mods/hoenn/lavender-coast-cut/mapa.png')
    tiles = bytes(array_values(new, 'sWorldTiles'))
    assert len(tiles) == 9216
    # Use the retired first tilemap + tiles as one allocation. Both screens can
    # read the other native tilemap, leaving the restored neighbors intact.
    tile_at, map_at = positions['sWorldTilemap']
    assert tile_at + len(tiles) <= 0x9187b8
    output[tile_at:tile_at + len(tiles)] = tiles
    for loader, length in zip(LOADERS, (0x179fc4, 0x17a2ec, 0x17a75e, 0x17abfa), strict=True):
        assert pointer(rom, loader) == 0x1ffda50 and rom[length:length + 2] == b'\x8e\x22'
        struct.pack_into('<I', output, loader, BASE + tile_at)
        output[length] = len(tiles) // 64
    for loader in (0x17a0b0, 0x17a490):
        assert pointer(rom, loader) == tile_at
        struct.pack_into('<I', output, loader, BASE + map_at)
    tilemap = struct.pack('<1024H', *array_values(new, 'sWorldTilemap'))
    output[map_at:map_at + len(tilemap)] = tilemap
    detail = bytes(array_values(new, 'sWorldDetailPixels'))
    for at in positions['sWorldDetailPixels']:
        output[at:at + len(detail)] = detail
    return decode_atlas(header).blue_pixels, hashes


def retire_fields(view, output, plan, cut, approved):
    rom = view.rom
    size = approved['sAtlasBackground']['size']
    old = rom[BACKGROUND:BACKGROUND + size]
    assert sha256(old).hexdigest() == approved['sAtlasBackground']['sha256']
    background = {}
    for ident, y, left, right in struct.iter_unpack('<HBBB', old):
        name = view.names[divmod(ident, 256)]
        background.setdefault(name, set()).update((x, y) for x in range(left, right))
    new_background = {name: coords.copy() for name, coords in background.items()}
    changed = {}

    def playable(point):
        name, x, y = point
        return point not in cut and (x, y) not in background.get(name, ()) and not view.word(*point) & 0xc00

    for row in plan['chunks']:
        name = row['name']
        points = {(x, y) for n, x, y in cut if n == name}
        if not points:
            continue
        assert all(view.word(name, x, y) == WATER for x, y in points)
        protected = [] if name in COASTS else _native_core_rectangles(view, row)
        edge = {(tx, ty) for x, y in points for n, tx, ty in view.neighbors((name, x, y))
                if n == name and view.word(n, tx, ty) == REEF}
        # Preserve all event anchors except the three swimmers that move with the cut.
        events = pointer(rom, view.headers[name] + 4)
        if events >= 0:
            for kind, (stride, xy) in enumerate(((24, 4), (8, 0), (16, 0), (12, 0))):
                table = pointer(rom, events + 4 + 4 * kind)
                for i in range(rom[events + kind]):
                    actor = table + i * stride
                    coord = struct.unpack_from('<hh', rom, actor + xy)
                    if coord in points or coord in edge:
                        assert kind == 0 and name in TRAINERS and u32(rom, actor + 16) == SCRIPTS[TRAINERS[name][0]]
        count = 0
        for x, y in points | edge:
            if any(l <= x < r and t <= y < b for l, t, r, b in protected):
                assert (x, y) not in points
                continue
            remains_edge = any(playable(p) for p in view.neighbors((name, x, y)))
            value = REEF if remains_edge else WATER
            if not remains_edge:
                new_background.setdefault(name, set()).add((x, y))
            if view.word(name, x, y) != value:
                struct.pack_into('<H', output, view.cell_offset(name, x, y), value)
                count += 1
        changed[name] = dict(posicoes=len(points), palavras_alteradas=count)
    runs = sorted((view.identity[name], y, left, right) for name, pts in new_background.items()
                  for y, left, right in _runs(pts))
    data = b''.join(struct.pack('<HBBB', *run) for run in runs)
    assert len(data) >= size and BACKGROUND + len(data) <= MOVES
    assert rom[BACKGROUND + size:BACKGROUND + len(data)] == b'\xff' * (len(data) - size)
    output[BACKGROUND:BACKGROUND + len(data)] = data
    lookup = 0x1a471c + 188
    assert struct.unpack_from('<III', rom, lookup) == (size // 5, struct.unpack_from('<H', old, (size // 10) * 5)[0], BASE + BACKGROUND)
    # The compiler folded the first midpoint's map ID into the binary search.
    struct.pack_into('<II', output, lookup, len(runs), runs[len(runs) // 2][0])
    return changed, len(runs)


def move_swimmers(view, output, cut):
    rom = view.rom
    cursor = 0x1ff1a00
    relocated = []
    for name, (script, dest, x, y) in TRAINERS.items():
        source = pointer(rom, view.headers[name] + 4)
        target = pointer(rom, view.headers[dest] + 4)
        assert source >= 0 and target >= 0 and rom[source] == 1 and rom[target] == 0
        actor = bytearray(rom[pointer(rom, source + 4):pointer(rom, source + 4) + 24])
        sx, sy = struct.unpack_from('<hh', actor, 4)
        assert (name, sx, sy) in cut and u32(actor, 16) == SCRIPTS[script]
        directions = {1: (0, 1), 2: (0, -1), 3: (-1, 0), 4: (1, 0)}
        dx, dy = directions[rom[0x55fb48 + actor[9]]]  # gInitialMovementTypeFacingDirections
        for distance in range(struct.unpack_from('<H', actor, 14)[0] + 1):
            point = (dest, x + dx * distance, y + dy * distance)
            assert point not in cut and struct.unpack_from('<H', output, view.cell_offset(*point))[0] == WATER
        struct.pack_into('<hh', actor, 4, x, y)
        src_events, dst_events = bytearray(rom[source:source + 20]), bytearray(rom[target:target + 20])
        src_events[0], dst_events[0] = 0, 1
        struct.pack_into('<I', src_events, 4, 0)
        struct.pack_into('<I', dst_events, 4, BASE + cursor + 40)
        bundle = src_events + dst_events + actor
        assert rom[cursor:cursor + len(bundle)] == b'\xff' * len(bundle)
        output[cursor:cursor + len(bundle)] = bundle
        struct.pack_into('<I', output, view.headers[name] + 4, BASE + cursor)
        struct.pack_into('<I', output, view.headers[dest] + 4, BASE + cursor + 20)
        cursor += len(bundle)
        relocated.append(dict(script=script, origem=[name, sx, sy], destino=[dest, x, y]))
    return relocated


def build(rom, edition):
    shop = ROOT / 'mods/hoenn/gen1-4-dewford-training/validation.json'
    signed = json.loads(shop.read_bytes())[edition]['coast_169']['rom_sha256']
    if sha256(rom).hexdigest() != signed:
        raise ValueError('A entrada precisa ser a candidata com costa, Atlas e Dewford da mesma edição')
    output = bytearray(rom)
    approved = json.loads(APPROVED.read_bytes())['builds']['4']['blocks']
    pixels, chart = update_chart(rom, output, approved)
    plan = json.loads(gzip.decompress(GEOMETRY.read_bytes()))
    plan['route_pixels'] = sorted(pixels)
    cut = plan_cut(plan)
    assert len(cut) == 1836
    view = Fields(rom)
    changed, runs = retire_fields(view, output, plan, cut, approved)
    assert len(changed) == 19
    actors = move_swimmers(view, output, cut)
    return output, dict(entrada=signed, rom_sha256=sha256(output).hexdigest(), arte=chart, mapas=changed,
                        faixas_de_cenario=runs, nadadores=actors)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('edition', choices=['Normal', 'Hard'])
    for name in ('rom', 'output', 'report'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    raw, report = build(args.rom.read_bytes(), args.edition)
    with args.output.open('xb') as stream:
        stream.write(raw)
    args.report.write_text(json.dumps(report, indent=2) + '\n')
    print(report['rom_sha256'], args.output)
