"""Verify the Atlas graphics actually loaded by mGBA in both menu and Pokédex."""
import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'mods/hoenn/porygon-prayer'))
from test_native import Run

SAVE = ROOT / 'Aqui/ia6-kanto/provas-percurso/crise/norman-24.sav'


def zoom_tiles(detail, left, top):
    """Encode the visible 224 × 112 crop of the approved 448 × 224 image in GBA tile order."""
    output = bytearray(32)
    for tile_y in range(14):
        for tile_x in range(28):
            for row in range(8):
                pos = (2 * top + 8 * tile_y + row) * 224 + left + 4 * tile_x
                output.extend(detail[pos:pos + 4])
    return bytes(output)


def check(library, rom, edition, lavender=False, pilots=False):
    approved = json.loads((ROOT / 'mods/hoenn/atlas-approved-routes/validation.json').read_bytes())
    name = f'Pokemon-Journey-Gen1-4-{edition}.gba'
    donor = (ROOT / 'roms/atlas-ABE-HJK' / name).read_bytes()
    assert sha256(donor).hexdigest() == approved['editions'][name]['rom_sha256']
    blocks = approved['builds']['4']['blocks']

    def asset(name):
        row = blocks[name]
        return donor[row['offset']:row['offset'] + row['size']]

    if lavender or pilots:
        sys.path.insert(0, str(ROOT / 'tools/hoenn'))
        import struct
        from atlas_surf_truth import ART_ARRAYS, array_values
        from prepare_atlas_route_pruning import edit_atlas
        from prepare_lavender_coast_cut import CUT
        lines = []
        for symbol in ART_ARRAYS:
            fmt = '<H' if symbol in ('sWorldPalette', 'sWorldTilemap') else '<B'
            values = ','.join(str(v) for v, in struct.iter_unpack(fmt, asset(symbol)))
            lines.append(symbol + '[] = {' + values + '}')
        header, _ = edit_atlas('\n'.join(lines), CUT)
        if pilots:
            from prepare_surf_pilots import PILOTS
            header, _ = edit_atlas(header, set.union(*PILOTS.values()))
        graphics_assets = {name: bytes(array_values(header, name))
                           for name in ('sWorldTiles', 'sWorldDetailPixels')}
    else:
        graphics_assets = {name: asset(name) for name in ('sWorldTiles', 'sWorldDetailPixels')}

    core = ctypes.CDLL(str(library.resolve()))
    output = {}
    # Stable symbols from the #155 campaign ELF. Both screens open through the Start menu.
    for screen, callback, state_var, zoom_offset, zoom_key, bg, palette_bank in (
            ('mapa', 0x0821e0e8, 0x02009a78, 2062, 256, 1, 0),
            ('pokedex', 0x0821e270, 0x02009a74, 40, 1, 3, 7)):
        with TemporaryDirectory() as temp:
            run = Run(core, rom, SAVE, Path(temp), field_callback=0x081a7a31)
            try:
                run.press(8, wait=100)
                count = core.read8(0x0203aeae)
                actions = [core.read8(0x0203aea0 + i) for i in range(count)]
                index, = [i for i, a in enumerate(actions)
                          if core.read32(0x09091950 + 8 * a + 4) & ~1 == callback]
                for _ in range(count):
                    if core.read8(0x0203ae9c) == index:
                        break
                    run.press(128)
                assert core.read8(0x0203ae9c) == index
                run.press(1, wait=400)
                if screen == 'pokedex':
                    for _ in range(30):
                        if core.read32(state_var):
                            break
                        run.press(1)
                core.frames(120, 0)
                state = core.read32(state_var)
                assert state and core.read8(state + zoom_offset) == 0
                graphics = 0x06000000 + ((core.read16(0x04000008 + 2 * bg) >> 2) & 3) * 0x4000

                def verify(address, expected):
                    actual = bytes(core.read8(address + i) for i in range(len(expected)))
                    if actual != expected:
                        index = next(i for i in range(len(actual)) if actual[i] != expected[i])
                        raise ValueError(f'{screen}: graphics differ at {address + index:#x}')
                    return sha256(actual).hexdigest()

                palette = verify(0x05000000 + palette_bank * 32, asset('sWorldPalette'))
                normal = verify(graphics, graphics_assets['sWorldTiles'])
                run.press(zoom_key, wait=100)
                assert core.read8(state + zoom_offset) == 1
                view = state + zoom_offset + (2 if screen == 'pokedex' else 1)
                left, top = core.read8(view), core.read8(view + 1)
                zoom = verify(graphics, zoom_tiles(graphics_assets['sWorldDetailPixels'], left, top))
                run.press(zoom_key, wait=100)
                assert core.read8(state + zoom_offset) == 0
                assert verify(graphics, graphics_assets['sWorldTiles']) == normal
                output[screen] = dict(paleta=palette, zoom_1x_e_retorno=normal, zoom_2x=zoom,
                                      origem_zoom_2x=[left, top])
            finally:
                core.stop()
    return dict(rom_sha256=sha256(rom.read_bytes()).hexdigest(), telas=output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('edition', choices=('Normal', 'Hard'))
    for name in ('library', 'rom', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--lavender', action='store_true', help='Comparar a VRAM com a arte do #162')
    args = parser.parse_args()
    args.output.write_text(json.dumps(check(args.library, args.rom, args.edition, args.lavender), indent=2) + '\n')
