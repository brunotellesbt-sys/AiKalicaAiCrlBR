"""Open the native Pokédex on both sides of the Sea465 edit, using a throwaway seen flag."""
import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
import tempfile

from percorrer import ROOT, Run, digest, image, profile, symbols

sys.path.insert(0, str(ROOT/'mods/hoenn/gen1-4-dewford-ivs'))
from test_services import Services

ENTRY = struct.Struct('<HHBBBB')
SPECIES = (456, 457)
MAP = 24417


def visit(core, folder, table, seed, species, site, path, version, eligible):
    def addr(key):
        return table[key][0]

    run = Run(core, folder/'pokeemerald.gba', seed, folder, addr('CB2_Overworld') | 1)
    try:
        # Same fixture as IA 5. No capture, map, party or habitat changes.
        assert addr('gStringVar4') == 0x0203aec0
        Services(run).native(addr('GetSetPokedexFlag'), species, 2)
        run.press(8, wait=100)
        items = [core.read8(addr('sCurrentStartMenuActions')+i) for i in range(core.read8(addr('sNumStartMenuActions')))]
        target, = [i for i, key in enumerate(items)
                   if core.read32(addr('sStartMenuItems')+8*key+4) & ~1 == addr('StartMenuPokedexCallback')]
        for _ in items:
            if core.read8(addr('sStartMenuCursorPos')) == target:
                break
            run.press(128)
        run.press(1, wait=400)
        view = core.read32(addr('sPokedexView'))
        assert view
        for _ in range(15000):
            current = core.read16(view+4*core.read16(view+0x100a))
            if current == species:
                break
            core.frames(1, 128 if current < species else 64)
        else:
            raise AssertionError(('Entry not found', species))
        core.frames(70, 0)
        for _ in range(16):
            run.press(1, wait=50)
            state = core.read32(addr('sWorldDex'))
            if state:
                break
        core.frames(100, 0)
        assert state and core.read16(state+4) == species

        def sprites():
            return [addr('gSprites')+68*core.read8(state+6+i) for i in range(core.read8(state+38))]

        def markers():
            # Read the stored world coordinates, including off-screen markers at 2x.
            return [(core.read16(obj+50), core.read16(obj+52)) for obj in sprites()]

        pages = []
        frames = {}
        navigation = []

        def check(page, focus, zoom):
            if version >= 12:
                assert core.read16(state+48) == page and core.read16(state+50) == len(pages)
            assert markers() == pages[page]
            assert core.read8(state+41) == focus and core.read8(state+40) == zoom
            navigation.append([page, focus, zoom])

        def capture(tag, center=None):
            file = path/f'{species}-{tag}.png'
            image(core).save(file)
            frames[file.name] = dict(sha256=digest(file), center=center,
                                     origin=[core.read8(state+42), core.read8(state+43)])

        # A real one-page species is also a control for the original 32-sprite limit.
        assert len(eligible) == (32 if species == 320 else 131 if version == 13 else 130)
        visible = eligible[:32] if version == 11 else eligible
        pages = [visible[i:i+32] for i in range(0, len(visible), 32)]
        for page in range(len(pages)):
            check(page, 0, 0)
            capture(f'page{page+1}')
            run.press(128, wait=50)
        check(0, 0, 0)
        if version == 11 or species == 320:
            # On v11, even a full cycle of the 32 zoom positions misses Sea465.
            assert site not in pages[0]
            run.press(1, wait=60)
            for focus in range(len(pages[0])):
                check(0, focus, 1)
                run.press(128, wait=20)
            check(0, 0, 1)
            capture('zoom')
        else:
            run.press(64, wait=50)
            check(4, 0, 0)
            page = 4 if version == 13 else 3
            if page != 4:
                run.press(64, wait=50)
                check(page, 0, 0)
            assert pages[page][2] == site and eligible.count(site) == 1
            for zoom in range(2):
                if zoom:
                    run.press(1, wait=50)
                    check(page, 0, 1)
                    run.press(64, wait=50)
                    check(page-1, 31, 1)
                    for focus in range(3):
                        run.press(128, wait=50)
                        check(page, focus, 1)
                left, top = core.read8(state+42), core.read8(state+43)
                sprite = sprites()[2]
                x, y = core.read16(sprite+32), core.read16(sprite+34)
                assert (x, y) == ((site[0]-left)*(1+zoom)+8, (site[1]-top)*(1+zoom)+24)
                for _ in range(49):
                    screen = image(core)
                    if screen.getpixel((x, y)) == (255, 214, 33):
                        break
                    core.frames(1, 0)
                else:
                    raise AssertionError(('Marker invisible', species, x, y, screen.getpixel((x, y))))
                capture(f'{1+zoom}x', [x, y])
        run.press(2, wait=160)
        assert not core.read32(addr('sWorldDex'))
        return dict(pages=pages, navigation=navigation, frames=frames)
    finally:
        core.stop()


def run(source, public, library, edition, version, output):
    output.mkdir(parents=True, exist_ok=True)
    seed = ROOT/f'Aqui/provas-ia2-gen1-4/24-insignias/{edition.lower()}-24-insignias.sav'
    table = symbols(source)
    core = ctypes.CDLL(str(library.resolve()))
    core.image.restype = ctypes.c_void_p
    with tempfile.TemporaryDirectory() as td:
        folder = Path(td)
        profile(source, public, edition, table, folder)
        rom = folder/'pokeemerald.gba'
        address, size = table['sWorldDexLocations']
        start = address-0x08000000
        raw = rom.read_bytes()[start:start+size]
        site = (176 if version == 11 else 178, 99)
        locations = list(ENTRY.iter_unpack(raw))
        assert [row for row in locations if row[1] == MAP and row[5] in (0, 4)] == [
            (species, MAP, *site, 0, 4) for species in SPECIES]
        if version == 13:
            site = (99, 35)
            assert [row for row in locations if row[1] == 0x6006] == [
                (species, 0x6006, *site, 0, 4) for species in SPECIES]
        report = dict(edition=edition, rom_sha256=digest(rom), seed_sha256=digest(seed),
                      elf_sha256=digest(source/'pokeemerald.elf'), version=version,
                      table_sha256=sha256(raw).hexdigest(), table_offset=start, cases={})
        (output/'locations.bin').write_bytes(raw)
        for species in (*SPECIES, 320):
            print(edition, version, species, flush=True)
            eligible = [(x, y) for s, _, x, y, _, cap in locations if s == species and cap in (0, 4)]
            report['cases'][species] = visit(core, folder, table, seed, species, site, output, version, eligible)
        (output/'area.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('source', 'public', 'library'):
        parser.add_argument(arg, type=Path)
    parser.add_argument('edition', choices=['Normal', 'Hard'])
    parser.add_argument('version', type=int, choices=[11, 12, 13])
    parser.add_argument('output', type=Path)
    run(**vars(parser.parse_args()))
