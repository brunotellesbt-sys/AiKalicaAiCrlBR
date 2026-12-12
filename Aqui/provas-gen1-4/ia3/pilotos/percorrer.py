"""Controller round trips, actual menu saves and both Atlas zooms on v11/v12."""
import argparse
import ctypes
import json
from hashlib import sha256
from pathlib import Path
from runpy import run_path
import struct
import sys
import tempfile

from zipfile import ZipFile

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(HERE.parent/'lavender-v10'), str(ROOT/'Aqui/integracao-ia1-pos-166')]
from gravar import AVATAR, FIELD, GRID, Run, prepare
from validar_migracao import digest, profile, symbols
from test_native import BUTTONS
from atlas_surf_source import CARDINAL, Source
from atlas_surf_route_borders import _neighbor
from prepare_surf_pilots import AREAS, TARGETS, LAYER, PARENT, COAST
from validate_atlas_approved_routes import capture_atlas
from validate_atlas_route_pruning_native import bind_chart_and_blocks
from validate_sevii_route_boundaries_source import elf_rom_bytes
from lavender_campanha import Fields
from verify_gen1_4_atlas_campaign import PACKS, install_birth_island

# Movements start at a recorded battery. A zero requests an actual blocked step.
START = {'paralela': ('JourneyAtlasSea144', 12, 4),
         'largo': ('JourneyAtlasSea243', 20, 12),
         'recife': ('JourneyAtlasSea419', 4, 28)}
BEFORE = {
    'paralela': ['U7', 'D7', 'L8', 'R8', 'R16', 'L16'],
    'largo': ['U8', 'L24', 'D8', 'U8', 'R24', 'D8', 'L24', 'R24', 'R24', 'L24'],
    'recife': ['U3', 'U0', 'D3', 'D8', 'U8'],
}
AFTER = {
    'paralela': ['D1', 'D0', 'U1', 'L8', 'D7', 'R2', 'R0', 'L2', 'U7',
                 'R24', 'D7', 'L3', 'L0', 'R3', 'U7', 'L16'],
    'largo': ['D2', 'D0', 'U2', 'L24', 'D2', 'D0', 'U2', 'R48', 'D8', 'L3', 'L0', 'R3', 'U8', 'L24'],
    'recife': ['U3', 'U0', 'D3', 'R16', 'U14', 'D14', 'L16'],
}
DIRECTIONS = dict(U='up', D='down', L='left', R='right')
MAPS = sorted('JourneyAtlas'+name for names in AREAS.values() for name in names)


def image(core):
    return Image.frombytes('RGBA', (240, 160), ctypes.string_at(core.image(), 240*160*4)).convert('RGB')


def grid_word(core, x, y):
    col, row = x+7, y+7
    width, height, address = (core.read32(GRID+i) for i in (0, 4, 8))
    assert address and 0 <= col < width and 0 <= row < height
    return core.read16(address + 2*(row*width+col)) & 0xffff


def journey(core, table, source, folder, edition, case, version, output):
    path = output/case
    path.mkdir(exist_ok=True)
    old = version == 11
    start = (START if old else TARGETS)[case]
    if old:
        seed = folder/'seed.sav'
        seed.write_bytes(prepare(edition, 'surf', *start))
    else:
        seed = path/'v11.sav'
    game = Run(core, folder/'pokeemerald.gba', seed, folder, table['CB2_Overworld'][0] | 1)
    frames = {}
    seams = []
    bumps = []

    zoom = {}

    def picture(label):
        file = path/f'v{version}-{label}.png'
        image(core).save(file)
        frames[file.name] = digest(file)
        if label.startswith('atlas-'):
            pointer = core.read32(table['sJourneyWorldMap'][0])
            zoom[label] = [core.read8(pointer+i) for i in range(2060, 2065)]

    def observe(p):
        n, x, y = p
        assert (game.location(), game.position()) == (divmod(source.identities[n], 256), (x, y)), (
            case, version, p, game.location(), game.position())
        assert game.var(0x40dc) == version and game.unlocked() and core.read8(table['gPlayerAvatar'][0]) & 8
        word = grid_word(core, x, y)
        assert word == source.word(*p) and word >> 10 == 4 and source.water(*p), (p, word)

    try:
        observe(start)
        picture('continue')
        saved = game.save_continue(path/f'v{version}.sav')
        observe(start)
        picture('reaberto')
        if not old:
            picture('referencia')
        p = start
        itinerary = (BEFORE if old else AFTER)[case]
        steps = [p]
        for instruction in itinerary:
            direction = DIRECTIONS[instruction[0]]
            dx, dy = CARDINAL[direction]
            count = int(instruction[1:])
            if count == 0:
                blocked = _neighbor(source, *p, dx, dy)
                word = grid_word(core, p[1]+dx, p[2]+dy)
                assert blocked and word == source.word(*blocked) and word & 0xc00, (p, blocked, hex(word))
                game.press(BUTTONS[direction], 72, 32)
                observe(p)
                bumps.append(dict(at=p, reef=blocked, direction=direction, word=word))
                picture(f'recife-{len(bumps)}')
            for _ in range(count):
                q = _neighbor(source, *p, dx, dy)
                assert q and _neighbor(source, *q, -dx, -dy) == p, (p, direction, q)
                crossing = p[0] != q[0]
                if crossing:
                    label = f'divisa-{len(seams)+1:02}'
                    picture(label+'-antes')
                    ahead = grid_word(core, p[1]+dx, p[2]+dy)
                    behind = grid_word(core, p[1], p[2])
                    # Capture during the scroll, before waiting for the new local
                    # coordinates (the intermediate Sea465 is only two rows high).
                    for _ in range(6):
                        core.frames(4, BUTTONS[direction])
                        if game.position() != p[1:]:
                            break
                    core.frames(4, 0)
                    picture(label+'-travessia')
                    core.frames(14, 0)
                    game.resume_walk()
                else:
                    game.walk(direction, 1)
                core.frames(35, 0)
                observe(q)
                if old and q == TARGETS[case] and 'v11-referencia.png' not in frames:
                    picture('referencia')
                if crossing:
                    picture(label+'-entrada')
                    after = grid_word(core, q[1], q[2])
                    back = grid_word(core, q[1]-dx, q[2]-dy)
                    # Each bank must render the adjacent water using its own
                    # metatile. Comparing only the elevation would hide a bad tile.
                    assert ahead == behind == source.word(*p)
                    assert after == back == source.word(*q)
                    for phase in range(1, 4):
                        core.frames(16, 0)
                        observe(q)
                        picture(label+f'-fase{phase}')
                    seams.append(dict(origin=p, destination=q, direction=direction,
                                      before=[behind, ahead], after=[back, after]))
                steps.append(q)
                p = q
        assert p == start and seams and f'v{version}-referencia.png' in frames, (case, p, start, seams)
        picture('volta')
        capture_atlas(dict(lib=core, s={k:v[0] for k, v in table.items()}, press=game.press,
                           step=lambda frames: core.frames(frames, 0), picture=picture))
        # The player marker covers the cul-de-sac from its own former lane.
        # Pan from a different trip so all four subpixels are unobstructed.
        if case == 'paralela':
            pointer = core.read32(table['sJourneyWorldMap'][0])
            for key, offset, minimum in [('right', 2063, 73), ('down', 2064, 48)]:
                for _ in range(14):
                    if core.read8(pointer+offset) >= minimum:
                        break
                    game.press(BUTTONS[key], 2, 24)
                assert core.read8(pointer+offset) >= minimum
            core.frames(32, 0)
            picture('atlas-sul')
        return dict(input_sha256=digest(seed), save_sha256=saved, steps=steps, seams=seams,
                    bumps=bumps, itinerary=itinerary, images=frames, atlas=zoom)
    finally:
        core.stop()


def compiled_tables(folder, table, version, output):
    rom = (folder/'pokeemerald.gba').read_bytes()
    prefix = 'sLavender' if version == 11 else 'sCoastal'
    result = {}
    for key, fmt in [('Rows', '<HBBBB2x'), ('Targets', '<HBB')]:
        address, size = table[prefix+key]
        offset = address - 0x08000000
        assert 0 <= offset < offset+size <= len(rom)
        data = rom[offset:offset+size]
        # The v12 migration must append to, never replace, the v11 entries.
        if version == 12:
            assert data.startswith((output/f'v11-{key}.bin').read_bytes())
        (output/f'v{version}-{key}.bin').write_bytes(data)
        result[key] = dict(offset=offset, size=size, sha256=sha256(data).hexdigest(),
                           entries=len(list(struct.iter_unpack(fmt, data))))
    return result


def legacy(core, table, folder, edition, baseline, output):
    """Skip v11 entirely on the fifteen pre-Lavender batteries of PR 180."""
    path = output/'legado'
    path.mkdir(exist_ok=True)
    result = {}
    with ZipFile(HERE.parent/'lavender-v10/baterias-v10.zip') as archive:
        for case, prior in baseline['cases'].items():
            battery = folder/'old.sav'
            battery.write_bytes(archive.read(f'{edition}/{case}.sav'))
            assert digest(battery) == prior['before_sha256']
            game = Run(core, folder/'pokeemerald.gba', battery, folder, table['CB2_Overworld'][0] | 1)
            try:
                for attempt in (1, 2):
                    assert game.var(0x40dc) == 12 and game.unlocked()
                    assert list(game.location()) == prior['map'] and list(game.position()) == prior['xy']
                    assert bool(core.read8(table['gPlayerAvatar'][0]) & 8) == prior['surf']
                    if attempt == 1:
                        saved = game.save_continue(path/f'{case}.sav')
                frame = path/f'{case}.png'
                image(core).save(frame)
                result[case] = dict(input_sha256=digest(battery), save_sha256=saved, frame_sha256=digest(frame))
            finally:
                core.stop()
    return result


def campaign_transfer(core, table, view, folder, edition, campaign, path, expected):
    """Use the actual menu and Continue on each authenticated public v11 build."""
    assert digest(campaign) == expected
    path.mkdir(exist_ok=True)
    result = {}
    for case, start in START.items():
        seed = folder/'seed.sav'
        seed.write_bytes(prepare(edition, 'surf', *start))
        result[case] = {}
        for version, rom, callback, avatar, point in (
                (11, campaign, FIELD, AVATAR, start),
                (12, folder/'pokeemerald.gba', table['CB2_Overworld'][0] | 1,
                 table['gPlayerAvatar'][0], TARGETS[case])):
            name, x, y = point
            saved = path/f'{case}-v{version}.sav'
            shot = path/f'{case}-v{version}.png'
            game = Run(core, rom, seed, folder, callback)
            try:
                for attempt in (1, 2):
                    assert game.location() == divmod(view.identities[name], 256) and game.position() == (x, y)
                    assert game.var(0x40dc) == version and game.unlocked() and core.read8(avatar) & 8
                    word = grid_word(core, x, y)
                    assert word >> 10 == 4
                    if attempt == 1:
                        game.save_continue(saved)
                image(core).save(shot)
                result[case][f'v{version}'] = dict(input_sha256=digest(seed), save_sha256=digest(saved),
                    frame_sha256=digest(shot), at=point, word=word)
                seed = saved
            finally:
                core.stop()
    return result


def replay(before, after, public, campaign, library, edition, output):
    output.mkdir(parents=True, exist_ok=True)
    core = ctypes.CDLL(str(library.resolve()))
    core.image.restype = ctypes.c_void_p
    report = dict(edition=edition, campaign_sha256=digest(campaign), public_sha256=digest(public))
    baseline = json.loads((HERE.parent/'lavender-v10'/f'{edition}-v11.json').read_bytes())
    fields = Fields(campaign.read_bytes())
    for version, directory in ((11, before), (12, after)):
        table = symbols(directory)
        assert table['gBackupMapLayout'][0] == GRID
        view = Source(directory)
        marker = directory/('.journey-'+(PARENT if version == 11 else LAYER))
        (output/f'v{version}-marker.json').write_bytes(marker.read_bytes())
        for name, expected in json.loads(marker.read_bytes())['prepared_sha256'].items():
            assert digest(directory/name) == expected
        art = view.js('.journey-'+(COAST if version == 11 else LAYER))['art_sha256']
        elf_rom_bytes((directory/'pokeemerald.elf').read_bytes(), (directory/'pokeemerald.gba').read_bytes())
        with tempfile.TemporaryDirectory() as td:
            folder = Path(td)
            rules = profile(directory, public, edition, table, folder)
            rom = folder/'pokeemerald.gba'
            row = dict(rom_sha256=digest(rom), compiled_sha256=digest(directory/'pokeemerald.gba'),
                       elf_sha256=digest(directory/'pokeemerald.elf'), marker_sha256=digest(marker),
                       migration=compiled_tables(folder, table, version, output),
                       rules_offset=rules, blocks=bind_chart_and_blocks(Source(folder), MAPS, art), cases={})
            if version == 11:
                assert row['rom_sha256'] == baseline['candidate_sha256']
                for key in ('elf_sha256', 'marker_sha256', 'compiled_sha256', 'rules_offset'):
                    assert row[key] == baseline[key]
                for n in MAPS:
                    assert fields.identity[n] == view.identities[n]
                    start, size = fields.grids[n], row['blocks'][n]['size']
                    assert fields.rom[start:start+size] == view.read(view.layout(n)['blockdata_filepath'])
            for case in START:
                print(edition, version, case, flush=True)
                row['cases'][case] = journey(core, table, view, folder, edition, case, version, output)
            if version == 12:
                print(edition, 'campaign v11 -> v12', flush=True)
                releases = json.loads((PACKS/'gen1-4-birth-island/manifest.json').read_bytes())[edition]
                row['campaign'] = campaign_transfer(core, table, view, folder, edition, campaign,
                                                    output/'campanha', releases['parent'])
                print(edition, 'Birth Island v11 -> v12', flush=True)
                installer = run_path(str(PACKS/'porygon-prayer/install.py'))
                birth = folder/'birth.gba'
                birth.write_bytes(install_birth_island(campaign.read_bytes(), edition, installer))
                report['birth_sha256'] = digest(birth)
                row['birth'] = campaign_transfer(core, table, view, folder, edition, birth,
                                                output/'birth', releases['target'])
                print(edition, 'v10 -> v12', flush=True)
                row['legacy'] = legacy(core, table, folder, edition, baseline, output)
            report[f'v{version}'] = row
            (output/'percurso.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('before', 'after', 'public', 'campaign', 'library'):
        parser.add_argument(arg, type=Path)
    parser.add_argument('edition', choices=['Normal', 'Hard'])
    parser.add_argument('output', type=Path)
    replay(**vars(parser.parse_args()))
