"""Build the two Gen 1–4 campaign patches, never installing the pilot ROM."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from struct import pack, unpack_from, iter_unpack
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PROOF = ROOT / 'Aqui/provas-gen1-4'
sys.path[:0] = [str(ROOT / 'tools/hoenn'), str(PROOF / 'ia4/lavender/transferencia')]
from transferir import BEACH, attach, patch
from cavernas import assemble
from costa_teste import register_coast
from margem import apply_chart, AREA, ARRAYS, coast, header
from prepare_lunar_beach import terrain, ORIGIN, WIDTH, HEIGHT
from atlas_surf_truth import decode_atlas
from atlas_surf_runtime import _chunks, _tables
from build_gen1_4_good_rod import apply, bps

# Hashes of the spatial indices compiled in the private 96.6 ELF (#220).
INDEX = {
    'chunks': '05ae12e9c17e6bee15265d2f91c5d289dd05273a003f9ef73bac8d35626169f1',
    'groups': '988a85626e6169d5dc11dddac4c21fde651ebc8d913746a78afb41dbd681cf19',
    'layouts': '60268ed1f845412321d616efeca3e3baa69283cefffb0dbe7894cfebd72bca92',
    'slots': 'e61655f581184b2df13a640b775a047ac7d8a9b3a292079f800eba3df82e94e4',
    'row_chunks': 'f5bf53a876df9e726a14ce54ec39f41f64c8b719588baf2c9982282da6392101',
    'rows': 'fb459ac6b0ee9ab1d6d667eee3ee9ddb5bb9688d90c8abe87a904247dd24717a',
    'owners': '00a8a5112cd625273effc63a948e0bb94c09e68e226ec22f2e54ee314a542746',
    'limits': '2583ab8c26dc97935687501106687fd89eccd083a764a48494ec6f0bfe30bab1',
}
BASE, LIMIT = 0x4DC000, 0x4E7000
KEY = 0x6006


def digest(data):
    return sha256(data).hexdigest()


def replace(rom, offset, expected, result):
    if len(result) != len(expected) or rom[offset:offset + len(expected)] != expected:
        raise ValueError(('Unexpected campaign bytes', hex(offset)))
    rom[offset:offset + len(expected)] = result


def point(rom, ref, old, new):
    replace(rom, ref, pack('<I', patch.BASE + old), pack('<I', patch.BASE + new))


def spatial(rom, add):
    chunks = bytes(rom[0x6F8E10:0x6F8E10 + 532 * 8])
    full = chunks + pack('<HhhBB', KEY, *ORIGIN, WIDTH, HEIGHT)
    plan = [dict(group=k >> 8, number=k & 255, origin=[x, y], width=w, height=h)
            for k, x, y, w, h in iter_unpack('<HhhBB', full)]
    t = _tables(_chunks(dict(scale=8, chunks=plan)))
    assert t['row_base'] == 7 and len(t['row_ranges']) == 22

    def table(name, blob, sources):
        if digest(blob) != INDEX[name]:
            raise ValueError(('Disagreement with compiled spatial table', name))
        start = add(blob)
        for old, refs in sources.items():
            for ref in refs:
                point(rom, ref, old, start)

    table('chunks', full, {0x6F8E10: [0x150060, 0x150144, 0x1501A0],
                           0x9ED8D4: [0x17B174], 0xAA7DC4: [0x1A594C]})
    table('slots', pack('<607H', *t['slots']),
          {0x6F8954: [0x15005C], 0x9ED418: [0x17B170], 0xAA7908: [0x1A5948]})
    groups = b''.join(pack('<HH', *g) for g in t['group_ranges'])
    assert digest(groups) == INDEX['groups']
    for off in (0x6F6F90, 0x918844, 0xAA09E4):
        replace(rom, off, groups[:-2] + pack('<H', 6), groups)
    table('row_chunks', pack('<647H', *t['row_chunks']),
          {0x6F83AC: [0x150148], 0xAA7360: [0x1A5964]})
    table('rows', b''.join(pack('<HHHxx', *row) for row in t['row_ranges']),
          {0x6F88B4: [0x150140], 0xAA7868: [0x1A5960]})
    for base, last in ((0x150084, 0x15008C), (0x1A57F6, 0x1A5800)):
        replace(rom, base, pack('<H', 0x3B09), pack('<H', 0x3B07))
        replace(rom, last, pack('<H', 0x2B13), pack('<H', 0x2B15))
    # Retain every old layout ID and leave the intervening interiors unmapped.
    table('layouts', rom[0x6F7F84:0x6F7F84 + 1064] + bytes(180 * 2) + pack('<H', 533),
          {0x6F7F84: [0x15019C]})
    # r2 = -1121. Unsigned (layout - 1121) < 713 now covers layout 1833.
    replace(rom, 0x15015A, bytes.fromhex('94468522438a63449200'),
            assemble(""".syntax unified
.cpu arm7tdmi
.thumb
    ldrh r3, [r0, #18]
    adds r3, r3, r2
    movs r2, #180
    lsls r2, r2, #2
    subs r2, #7
""")[:10])
    table('limits', rom[0x6F701C:0x6F701C + 493 * 8] + pack('<HHHxx', KEY, 299, 579),
          {0x6F701C: [0x151F80]})
    for off in (0x151E66, 0x151E8E):
        replace(rom, off, bytes([238]), bytes([239]))
    table('owners', rom[0x89F930:0x89F93C] + pack('<H', 0x4C12 + 1),
          {0x89F930: [0x89F928]})
    replace(rom, 0x89F92C, pack('<I', 6), pack('<I', 7))


def points(rom, add):
    # The campaign has its own names and current locations. Keep all 1220.
    name = add(bytes.fromhex('c7c9c9c8aebeccbfbbc700bcbfbbbdc2ff'))  # MOON-DREAM BEACH
    old = 0x9E6FE8
    records = rom[old:0x9EA918]
    assert len(records) == 1220 * patch.POINT.size
    assert not any(row[0] == KEY for row in patch.POINT.iter_unpack(records))
    pos = add(records + patch.POINT.pack(KEY, 209, 99, 32, patch.BASE + name))
    for ref, offset in ((0x17AA0C, 0), (0x17ADFC, 0), (0x17AEE8, 0),
                        (0x17AF5C, 0), (0x17AF68, 2), (0x17B17C, 4)):
        point(rom, ref, old + offset, pos + offset)
    for off in (0x17AA24, 0x17AEEC, 0x17AF60):
        replace(rom, off, pack('<I', 1220), pack('<I', 1221))


def migration(rom, add):
    routine = add(assemble((HERE / 'geometry.s').read_text()))
    diff = routine - (0x188D34 + 4)
    assert 0 < diff < 0x400000 and diff % 2 == 0
    replace(rom, 0x188D34, bytes.fromhex('95f7b4fb'),
            pack('<HH', 0xF000 | (diff >> 12), 0xF800 | ((diff >> 1) & 2047)))
    for stamp in (0x189030, 0x1A2A64):
        replace(rom, stamp, bytes([12, 33]), bytes([13, 33]))


def build(parent, ed):
    if not __debug__:
        raise ValueError('Enable assertions')
    before = {
        'Normal': 'efda855c37a2b09c52efbdee3b2e1fd148923a93454ca3f5a541c1c71d5c1a02',
        'Hard': '672aa61a6009828f30d94163f229296f19fb3a46bcdf6164272b302d1d758045',
    }
    if digest(parent) != before[ed]:
        raise ValueError('Expected the campaign with port calls (#243)')
    rom = bytearray(parent)
    cursor = BASE
    # Bank zero is empty here. Protect the live port circuit and all 1903
    # ordinary trainer records, including the overlapping numeric IDs.
    assert unpack_from('<II', rom, 0x16FFE0) == (1903*52, patch.BASE + 0x4DBC78)
    assert 0x4DBC78 <= BASE < LIMIT <= 0x4DBC78 + 1300*52
    if any(rom[BASE:LIMIT]):
        raise ValueError('Occupied campaign reserve')

    def add(blob):
        nonlocal cursor
        start = cursor
        cursor += (len(blob) + 3) & ~3
        if cursor > LIMIT:
            raise ValueError('Overflow in lunar campaign reserve')
        rom[start:start + len(blob)] = blob
        return start

    with ZipFile(PROOF / 'ia3/lua/provas.zip') as proof:
        original, _ = coast(proof)
        blue = set(decode_atlas(header(original)).blue_pixels)
        cave = patch.ptr(rom, patch.header(rom, 94, 88))
        assert unpack_from('<II', rom, cave) == (33, 33)
        grid = patch.ptr(rom, cave + 12)
        blocks = terrain(blue, lambda x, y: unpack_from('<H', rom, grid + 2*(33*y+x))[0])
        assert blocks == proof.read('praia.bin')
        register_coast(rom, BEACH, add, blocks)
        art = apply_chart(rom, proof, ed)
    rom[:] = attach(rom)
    assert digest(rom[AREA]) == '14d89b830aff3b12924729e976114e67e828d252254c3c03cff704cef2f4f5e9'
    spatial(rom, add)
    points(rom, add)
    migration(rom, add)
    assert len(rom) == len(parent) == 0x2000000
    return bytes(rom), dict(parent_sha256=digest(parent), rom_sha256=digest(rom),
                            reserve=[BASE, cursor], chart=art, area=digest(rom[AREA]))


def chart_png(data):
    """Decode the 1x chart from the cartridge for the player and the download guide."""
    from io import BytesIO
    from PIL import Image

    with ZipFile(PROOF / 'ia3/lua/provas.zip') as proof:
        arrays = {k: data[p[0]:p[0] + proof.getinfo('v12/' + k + '.bin').file_size]
                  for k, p in ARRAYS.items()}
    chart = decode_atlas(header(arrays))
    palette = [tuple(((color >> shift) & 31) * 255 // 31 for shift in (0, 5, 10))
               for color in chart.palette]
    image = Image.new('RGB', (chart.width, chart.height))
    image.putdata([palette[i] for i in chart.indices])
    raw = BytesIO()
    image.resize((chart.width*5, chart.height*5), Image.Resampling.NEAREST).save(raw, format='PNG')
    return raw.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('parents', type=Path, help='Folder containing Normal.gba and Hard.gba from #243')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir(exist_ok=True, parents=True)
    manifest = {}
    for ed in ('Normal', 'Hard'):
        parent = (args.parents / (ed + '.gba')).read_bytes()
        data, report = build(parent, ed)
        image = chart_png(data)
        if ed == 'Normal':
            (args.output / 'mapa.png').write_bytes(image)
        else:
            assert (args.output / 'mapa.png').read_bytes() == image
        delta = bps(parent, data)
        assert apply(delta, parent) == data
        manifest[ed] = dict(report, bps_sha256=digest(delta))
        (args.output / (ed + '.bps')).write_bytes(delta)
        (args.output / (ed + '.gba')).write_bytes(data)
    (args.output / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__':
    main()
