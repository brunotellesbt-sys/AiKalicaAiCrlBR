"""Confira os registros do mGBA e, com --campaign, os dois BPS sobre a campanha #183."""
import argparse
import gzip
import json
from pathlib import Path
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PROGRESS = ROOT / 'Aqui' / 'ia6-kanto' / 'progressao-17-22'
sys.path.insert(0, str(PROGRESS))
from verificar import check_state, controls, digest, manifest, sections, u16


def check_patch(source, patch, meta):
    sys.path.insert(0, str(ROOT / 'tools' / 'hoenn'))
    from build_gen1_4_wishstar_clue import apply, encode, NEW, OLD, title_offset

    assert digest(source) == meta['input_sha256']
    target = apply(patch, source)
    assert digest(target) == meta['output_sha256']
    assert len(source) == len(target)
    assert encode(OLD) not in target and target.count(encode(NEW)) == 1
    offset = int(meta['text_offset'], 16)
    assert target.index(encode(NEW)) == source.index(encode(OLD)) == offset
    assert meta['text_capacity'] == len(encode(OLD)) == 119
    assert meta['text_size'] == len(encode(NEW)) == 105
    road = title_offset(target, 0x182b, 0x46, 138, 94, 'WISHSTAR CHAMBER')
    fiery = title_offset(target, 0x180e, 0x4a, 48, 75, 'MAGMA HEART')
    assert meta['title_pointers'] == {'VictoryRoad_1F': hex(road), 'FieryPath': hex(fiery)}
    restored = bytearray(target)
    for start, size in ((offset, 119), (road, 4), (fiery, 4)):
        restored[start:start+size] = source[start:start+size]
    assert restored == source


def story(raw):
    active = sections(raw)[1]
    block = b''.join(active[i][:3968] for i in (1, 2, 3))
    rescue, titans, travelers = [u16(block, 8600+2*n) for n in (0xe5, 0x9b, 0xff)]
    caught = bool(block[7728+0x1b2b//8] & (1 << (0x1b2b % 8)))
    return rescue, titans, travelers, caught


def check_game(ed, logs, saves, earlier, baseline):
    rows = logs['tests']

    def step(key, filename, output=None):
        row = rows[key]
        raw = saves.read(f'{ed}/{filename}.sav') if filename else earlier
        assert digest(raw) == row['input']
        controls(row, 0 if key == 'scene/back' else 1900)
        check_state(raw, row['start'])
        if output:
            saved = saves.read(f'{ed}/{output}.sav')
            assert digest(saved) == row['output']
            generation, active, _ = sections(raw)
            new, _, previous = sections(saved)
            assert new == generation+1 and previous == active
            raw = saved
        check_state(raw, row['end'])
        assert len(row['end']['badges']) == 22
        return row

    for key, source, rescue, titans in [('pre', None, 0, 0), ('ship', 'resgate-fast', 4, 0),
                                        ('post', 'scene', 4, 1)]:
        row = step(key, source)
        assert row['end']['map'] == ['AbandonedShip_HiddenFloorRooms', 36, 3]
        assert (row['rescue'], row['titans'], row['travelers']) == (rescue, titans, 13965)
        assert 'battle' not in row
    assert baseline['previous'] == rows['ship']
    for key, area, room, x, y in [('road', 'VictoryRoad_1F', '0385', 20, 23),
                                 ('fiery', 'FieryPath', '0485', 10, 23)]:
        row = step(key, 'resgate-fast')
        assert row == baseline['previous-'+key]
        assert row['start']['map'][0] == row['end']['map'][0] == area
        assert row['room']['map'] == ['JourneyLegendRoom'+room, x, y]
    for file, r, t in [('harbor', 3, 0), ('resgate-fast', 4, 0), ('scene', 4, 1),
                       ('titas-fast', 4, 8), ('center', 4, 8), ('titas', 4, 8)]:
        assert story(saves.read(f'{ed}/{file}.sav')) == (r, t, 13965, False)
    harbor = step('harbor', 'harbor')
    assert harbor['source'] == rows['ship']['input']
    assert harbor['start']['map'][0] == 'JourneySootopolisHarbor'
    assert (harbor['before'], harbor['after']) == (3, 4)
    scene = step('scene', 'resgate-fast', 'scene')
    assert sum(n < 8 for n in scene['start']['badges']) == 6
    assert scene['start']['map'] == ['VictoryRoad_1F', 38, 4]
    assert scene['end']['map'] == ['JourneyLegendRoom0385', 17, 21]
    assert (scene['before'], scene['after'], scene['caught']) == (0, 1, False)
    back = step('scene/back', 'scene')
    assert back['after'] == 1 and back['end']['map'] == ['VictoryRoad_1F', 38, 3]
    step('center', 'titas-fast', 'center')
    hall = step('titas', 'center', 'titas')
    fight = hall['battle']
    assert (fight['trainer'], fight['outcome'], len(fight['opponent'])) == (1588, 1, 3)
    assert hall['end']['map'][0] == 'JourneyGalacticHall'
    for key in ('scene', 'titas'):
        reload = rows[key+'/reload']
        assert reload['input'] == rows[key]['output']
        assert reload['continued'] == rows[key]['end']
        controls(reload, 0)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Execute sem -O para manter as verificações ativas.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--campaign', type=Path)
    parser.add_argument('--interiors-area', type=Path)
    args = parser.parse_args()
    baseline = json.loads(gzip.decompress((HERE / 'provas/mgba.json.gz').read_bytes()))
    for folder, campaign in [(HERE, args.campaign), (HERE / 'interiores-area', args.interiors_area)]:
        metadata = json.loads((folder / 'validation.json').read_text())
        data = json.loads(gzip.decompress((folder / 'provas/mgba.json.gz').read_bytes()))
        with ZipFile(folder / 'provas/partidas.zip') as saves, ZipFile(PROGRESS / 'partidas.zip') as early:
            for ed in ('Normal', 'Hard'):
                meta = metadata[ed]
                if folder == HERE:
                    parent = manifest('rival-team-fix')[ed]['campanha']['output_sha256']
                    assert parent == meta['input_sha256']
                assert (data[ed]['parent'], data[ed]['rom']) == (meta['input_sha256'], meta['output_sha256'])
                patch = (folder / meta['patch']).read_bytes()
                assert digest(patch) == meta['patch_sha256']
                if campaign:
                    rom = campaign / f'Pokemon-Journey-Gen1-4-{ed}.gba'
                    check_patch(rom.read_bytes(), patch, meta)
                check_game(ed, data[ed], saves, early.read(f'{ed}/Kanto/22-ship-center.sav'), baseline[ed])
                print(folder.name, ed, 'registros e saves conferidos', 'com aplicação do BPS' if campaign else '')
