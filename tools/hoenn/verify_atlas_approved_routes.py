"""Rebuild each downloadable edition and inspect its chart, field terrain and mGBA trips."""
from io import BytesIO
import json
import struct
from zipfile import ZipFile

from PIL import Image

from atlas_surf_geometry import rasterize
from atlas_surf_truth import ART_ARRAYS, decode_atlas
from prepare_atlas_approved_routes import A, B, E, REMOVED
from validate_atlas_approved_routes import A_TRIP, B_TRIP, TRIP, BARRIERS
from verify_atlas_route_pruning import ROOT, DIRECTORY as PREVIOUS, apply, sha
from verify_versions import VARIANTS

DIRECTORY = ROOT / 'mods/hoenn/atlas-approved-routes'
DOWNLOADS = ROOT / 'roms/atlas-ABE-HJK'
MAP = 'mapa-ABE-HJK.png'
# Native packed map ID, world origin and layout width.
LAYOUTS = {
    23134: ('JourneyAtlasScene015', 902, 439, 55),
    23371: ('JourneyAtlasScene028', 1298, 498, 32),
    23297: ('JourneyAtlasSea101', 864, 448, 32),
    23303: ('JourneyAtlasSea107', 896, 456, 6),
    23383: ('JourneyAtlasSea187', 1280, 512, 18),
    23808: ('JourneyAtlasSea300', 1480, 640, 24),
}
# Expected map and local coordinates on Continue, before and after the migration.
SAVES = {
    'A': (([91, 7], [4, 4]), ([90, 94], [8, 17])),
    'B': (([93, 0], [4, 12]), ([93, 0], [4, 6])),
    'E': (([91, 75], [2, 18]), ([91, 75], [15, 18])),
}


def checked(raw, digest):
    assert sha(raw) == digest
    return raw


def check_boot(report, rom_hash, battery_hash, location, version):
    for flag in ('passed', 'controllers_only', 'no_game_memory_writes', 'fresh_rom_boot_to_title',
                 'fresh_rom_title_to_new_game', 'bundled_save_continue_to_field'):
        assert report[flag], flag
    assert report['rom_sha256'] == rom_hash and report['bundled_save_sha256'] == battery_hash
    last = report['runs'][-1]
    assert (last['field_map'], last['player_tile']) == location
    assert last['geometry_version'] == version and last['player_surfing'] and last['player_elevation'] == 1


def check_native(bundle, row, build, battery_hashes, blocks=None):
    with ZipFile(BytesIO(bundle)) as z:
        report = json.loads(z.read('navigation.json'))
        assert report['rom_sha256'] == row['rom_sha256'] and report['elf_sha256'] == build['elf_sha256']
        assert report['marker_sha256'] == build['marker_sha256']
        assert report['trips'] == [list(point) for trip in (A_TRIP, B_TRIP, TRIP)
                                   for point in trip[1:] + trip[-2::-1]]
        landing = report['landing']
        assert [landing['map'], *landing['tile']] == list(A_TRIP[-1])
        assert not landing['surfing'] and landing['active_surf_blobs'] == 0
        assert landing['elevation'] == landing['tile_elevation'] == 3
        assert landing['object_visible'] and landing['sprite_visible']
        assert len(report['reef']) == len(BARRIERS)
        for record, (label, point, dx, dy, _) in zip(report['reef'], BARRIERS):
            assert record == dict(lane=label, start=list(point), target=[point[0], point[1]+dx, point[2]+dy],
                                  word=0x1643, frames=90)
        captures = {b[0]+'.png' for b in BARRIERS} | {'ilha-A.png', 'atlas-1x.png', 'atlas-2x.png'}
        # The island detour crosses the six-tile-wide Sea107 between the two waypoints.
        a_seams = [(('JourneyAtlasSea101',31,28), ('JourneyAtlasSea107',0,20)),
                   (('JourneyAtlasSea107',5,20), ('JourneyAtlasScene015',0,37))]
        e_seams = [(('JourneyAtlasSea187',4,0), ('JourneyAtlasSea170',4,13)),
                   (('JourneyAtlasSea170',17,2), ('JourneyAtlasScene028',0,2))]
        expected_edges = []
        for outward in (a_seams, e_seams):
            expected_edges.extend(outward)
            expected_edges.extend((dest, src) for src, dest in reversed(outward))
        edges = []
        widths = {v[0]: v[3] for v in LAYOUTS.values()}
        widths['JourneyAtlasSea170'] = 18
        sizes = {name: build['blocks'][name]['size'] for name in widths}
        for i, crossing in enumerate(report['crossings'], 1):
            target, x, y = crossing['entry']
            width = widths[target]
            offsets = [[dx,dy] for dy in range(-2,3) for dx in range(-2,3)
                       if 0 <= x+dx < width and 0 <= y+dy < sizes[target]//(2*width)]
            assert crossing['frame'] == f'divisa-{i}' and crossing['offsets'] == offsets
            assert len(offsets) >= 9 and crossing['before'] == crossing['after']
            if blocks is not None:
                expected = [struct.unpack_from('<H', blocks[target], 2*((y+dy)*width+x+dx))[0]
                            for dx,dy in offsets]
                assert crossing['before'] == expected
            edges.append((tuple(crossing['source']), tuple(crossing['entry'])))
            captures.update((f'divisa-{i}-antes.png', f'divisa-{i}-depois.png'))
        assert edges == expected_edges
        assert set(report['captures']) == captures
        for name, digest in report['captures'].items():
            frame = Image.open(BytesIO(checked(z.read(name), digest))).convert('RGB')
            assert frame.size == (240, 160) and frame.getextrema()[0][1] > frame.getextrema()[0][0]
            if name == 'ilha-A.png':
                # The dismounted avatar has exposed sand at both sides and sea below.
                assert all(frame.getpixel(at) == (239,231,140) for at in ((112,78), (127,78)))
                assert frame.getpixel((120,70)) == (255,107,74)
                assert all(frame.getpixel(at) in {(82,107,214), (107,132,214)}
                           for at in ((120,89), (120,92)))
            if name == 'atlas-1x.png':
                ocean = [(8+x, 24+y) for x, y in A | B | {(161, 64), (162, 64)}]
                lanes = [(168, 88), (172, 88), (169, 86), (120, 83), (195, 105)]
            elif name == 'atlas-2x.png':
                ocean, lanes = [(122,76), (124,76), (126,76)], [(120,76), (128,76)]
            else:
                continue
            for point in ocean:
                assert frame.getpixel(point) == (115,189,239), (name, point)
            for point in lanes:
                assert frame.getpixel(point) == (49,107,181), (name, point)
        assert report['saves'].keys() == SAVES.keys()
        for lane, (_, target) in SAVES.items():
            saved = report['saves'][lane]
            battery = z.read(f'v10-{lane}.sav')
            assert len(battery) == 131072 and sha(battery) == saved['battery_sha256']
            assert saved['old_battery_sha256'] == battery_hashes[lane]
            for step, digest in [('first', battery_hashes[lane]), ('second', sha(battery))]:
                check_boot(json.loads(z.read(f'{lane}-{step}/cold-boot.json')), row['rom_sha256'], digest, target, 10)


def check_chart(blocks, base, previous):
    header = []
    for key in ART_ARRAYS:
        fmt = 'H' if key in ('sWorldTilemap', 'sWorldPalette') else 'B'
        values = [str(v) for v, in struct.iter_unpack('<'+fmt, blocks[key])]
        header.append(key+'[] = {'+','.join(values)+'}')
    atlas = decode_atlas('\n'.join(header))
    palette = [tuple(((v >> shift) & 31)*255//31 for shift in (0,5,10)) for v in atlas.palette]
    im = Image.new('RGB', (atlas.width, atlas.height))
    im.putdata([palette[index] for index in atlas.indices])
    with Image.open(DIRECTORY / MAP) as target, Image.open(PREVIOUS / 'mapa-HJK.png') as parent:
        assert target.size == parent.size == (1120,560)
        assert im.resize(target.size, Image.Resampling.NEAREST).tobytes() == target.convert('RGB').tobytes()
        old = parent.convert('RGB').resize(im.size, Image.Resampling.NEAREST)
        for y in range(atlas.height):
            for x in range(atlas.width):
                if (x,y) in REMOVED:
                    assert old.getpixel((x,y)) == (49,106,180) and atlas.pixel((x,y)) == 1
                else:
                    assert im.getpixel((x,y)) == old.getpixel((x,y))
    key = 'sWorldDetailPixels'
    detail = blocks[key]
    pos = -1
    while True:
        pos = base.find(detail[:512], pos+1)
        assert pos >= 0, 'Parent detail atlas missing'
        old = bytearray(base[pos:pos+len(detail)])
        if sha(old) == previous[key]['sha256']:
            break
    for x,y in REMOVED:
        for yy in (2*y, 2*y+1):
            i = yy*atlas.width + x
            low, high = old[i] & 15, old[i] >> 4
            old[i] = (1 if low == 2 else low) | ((1 if high == 2 else high) << 4)
    assert old == detail


def check_terrain(blocks, base):
    ends = {(109,57), (116,59), (185,80), (187,82), (160,64), (164,64)}
    cut = rasterize(REMOVED | ends) - rasterize(ends)
    assert len(cut) == 708
    background = {(m,x,y) for m,y,left,right in struct.iter_unpack('<HBBB',blocks['sAtlasBackground'])
                  if m in LAYOUTS for x in range(left,right)}
    def word(m, x, y):
        name, _, _, width = LAYOUTS[m]
        raw = blocks[name]
        assert 0 <= x < width and 0 <= y < len(raw)//(2*width)
        return struct.unpack_from('<H', raw, 2*(y*width+x))[0]
    moves = blocks['sJourneyPrunedRouteMoves']
    record = struct.Struct('<HBBHBBB3x')
    historical = moves[:-len(cut)*record.size]
    assert len(historical) == 877*record.size and historical in base
    origins = set()
    for m,x,y,d,tx,ty,surf in record.iter_unpack(moves[len(historical):]):
        _,ox,oy,_ = LAYOUTS[m]
        origins.add((ox+x,oy+y))
        assert word(m,x,y) == (0x112b if (m,x,y) in background else 0x1643)
        assert word(d,tx,ty) == 0x112b and (d,tx,ty) not in background and surf == 1
        _,ox,oy,_ = LAYOUTS[d]
        assert (ox+tx,oy+ty) not in cut
    assert origins == cut
    assert all(word(23134,x,y) == 0x112b and (23134,x,y) not in background
               for x in range(19,22) for y in (32,33))
    dex = bytearray(blocks['sWorldDexLocations'])
    for species,cap in ((320,4), (321,4), (366,9), (367,9), (368,9)):
        new = struct.pack('<HHBBBB',species,23303,112,59,0,cap)
        assert dex.count(new) == 1
        index = dex.index(new)
        assert index%8 == 0
        dex[index+5] = 57
    assert dex in base, 'Additional AREA markers changed'


def stage(games, profiles):
    info = json.loads((DIRECTORY / 'validation.json').read_bytes())
    previous = json.loads((PREVIOUS / 'validation.json').read_bytes())['compiled_ranges']
    assert set(info['editions']) == set(profiles) == set(VARIANTS) | {'Pokemon-Journey-TESTE.gba'}
    assert info['layer'] == 'atlas-approved-routes' and info['builds'].keys() == {'4','9'}
    checked((DIRECTORY / MAP).read_bytes(), info['map_png_sha256'])
    parent_hash = json.loads((ROOT / 'mods/hoenn/pwt-arena-positions/validation.json').read_bytes())['compiled_rom_sha256']
    for lane, (origin, _) in SAVES.items():
        name = 'v9.sav' if lane == 'E' else f'v9-{lane}.sav'
        prior = checked((DIRECTORY / name).read_bytes(), info['old_battery_sha256'][lane])
        assert len(prior) == 131072
        check_boot(json.loads((DIRECTORY / f'v9-{lane}-boot.json').read_bytes()), parent_hash, sha(prior), origin, 9)
    for name, row in info['editions'].items():
        stem = name[:-4]
        base = checked((games / name).read_bytes(), profiles[name]['rom_sha256'])
        assert sha(base) == row['base_sha256']
        patch = checked((DIRECTORY / (stem+'.bps')).read_bytes(), row['patch_sha256'])
        rom = checked(apply(patch, base), row['rom_sha256'])
        assert len(rom) == len(base) == 33554432 and rom == (DOWNLOADS / name).read_bytes()
        assert rom[0xa0:0xbe] == base[0xa0:0xbe]
        cap, hard = VARIANTS.get(name,(1025,False))
        build = info['builds']['4' if cap == 493 else '9']
        assert build['parent'] == ('phione-frontier' if cap == 493 else 'pwt-arena-positions')
        r, t = build['rules'], build['review']
        assert rom[r:r+4] == struct.pack('<HBB',cap,hard,0) and rom[t] == name.endswith('-TESTE.gba')
        canonical = bytearray(rom)
        canonical[0xa0:0xbe] = bytes.fromhex(build['header'])
        canonical[r:r+4] = struct.pack('<HBB',1025,1,0)
        canonical[t] = 0
        checked(canonical, build['compiled_rom_sha256'])
        expected = set(previous) | {v[0] for v in LAYOUTS.values()} | {
            'sWorldDexLocations','sAtlasBackground','sJourneyPrunedRouteMoves','JourneyAtlasSea170'}
        assert set(build['blocks']) == expected
        blocks = {}
        for key, ref in build['blocks'].items():
            offset, size = ref['offset'], ref['size']
            assert size > 0 and 0 <= offset <= len(rom)-size
            blocks[key] = checked(rom[offset:offset+size],ref['sha256'])
            if key in previous and key not in ART_ARRAYS:
                assert ref['sha256'] == previous[key]['sha256']
        check_chart(blocks, base, previous)
        check_terrain(blocks, base)
        bundle = checked((DIRECTORY / (stem+'.zip')).read_bytes(),row['native_zip_sha256'])
        check_native(bundle, row, build, info['old_battery_sha256'], blocks)
        if name == 'Pokemon-Journey-Gen1-4-Normal.gba':
            with ZipFile(BytesIO(bundle)) as z:
                for image in ('atlas-1x.png','atlas-2x.png','ilha-A.png'):
                    assert (DIRECTORY / image).read_bytes() == z.read(image)
    for name in profiles:
        (games / name).write_bytes((DOWNLOADS / name).read_bytes())
    return {name: {**profile, 'rom_sha256': info['editions'][name]['rom_sha256']}
            for name,profile in profiles.items()}
