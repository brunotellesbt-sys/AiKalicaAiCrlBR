"""Check the two Gen 1–4 integrations and their native evidence before staging."""
import json
import struct
from io import BytesIO
from zipfile import ZipFile

from verify_atlas_route_pruning import ROOT, apply, sha
from verify_pwt_official_review import checked

DIRECTORY = ROOT / 'mods/hoenn/phione-frontier'
EDITIONS = ('Normal', 'Hard')


def verify_native(bundle, edition, rom_hash, elf_hash):
    with ZipFile(BytesIO(bundle)) as proof:
        batteries = ROOT / 'mods/hoenn/frontier-qualifier-access/provas'
        cases = {str(n): batteries / f'{edition.lower()}-dewford-{n}.sav' for n in (17, 18, 20)}
        cases['after-win'] = ROOT / 'Aqui/provas-ia2-gen1-4/qualificatoria-20' / f'{edition.lower()}-qualificatoria-vencida.sav'
        cases['regular'] = ROOT / 'mods/hoenn/gen1-4-postgame-repairs/provas' / f'{edition.lower()}-tidal-slateport.sav'
        for case, original in cases.items():
            folder = f'trip-{case}/'
            row = json.loads(proof.read(folder + 'trip.json'))
            assert row['source_save_sha256'] == sha(original.read_bytes())
            assert (row['rom_sha256'], row['elf_sha256']) == (rom_hash, elf_hash)
            assert row['qualifier_won'] == row['initial_placement'] == (case in ('regular', 'after-win'))
            if case.isdigit():
                assert row['badges'] == int(case)
            else:
                assert row['champion'] == row['met_scott'] == (case == 'regular')
            if case in ('17', 'after-win'):
                assert row['response'] == 'LavenderNetwork_FrontierText' and row['voyage_observations'] == 0
                assert 'continue_map' not in row
            else:
                expected = 'Journey_Ferry_BoardText' if case == 'regular' else 'LavenderNetwork_QualifierBoardText'
                assert row['response'] == expected and row['voyage_observations'] >= 8
                assert row['continue_map'] == 'BattleFrontier_OutsideWest' and row['continue_position'] == [20, 71]
                battery = proof.read(folder + 'frontier.sav')
                assert len(battery) == 131072 and sha(battery) == row['battery_sha256']
        for case in ('forward', 'reverse', 'negative'):
            row = json.loads(proof.read(case + '/resultado.json'))
            assert (row['rom_sha256'], row['edicao'], row['caso']) == (rom_hash, edition, case)
            if case == 'negative':
                assert row['compatibilidade_nativa'] == 0 and row['passos_sem_ovo'] >= 4096
            else:
                assert row['passos_ate_receber_ovo'] > 0 and row['passos_ate_eclosao'] > 0
                for name in ('initial', 'egg', 'hatched'):
                    assert len(proof.read(f'{case}/{name}.sav')) == 131072
        world = json.loads(proof.read('world/mundo.json'))
        assert world['rom_sha256'] == rom_hash and world['especies_auditadas'] == 1025
        assert (world['marcadores_phione'], world['marcadores_manaphy']) == (0, 1)
        assert all(world[key] for key in ('saida_da_camara', 'manaphy_visivel',
                                          'ovo_antigo_incompativel_descartado', 'pais_antigos_preservados'))


def stage(games, profiles):
    manifest = json.loads((DIRECTORY / 'validation.json').read_bytes())
    marker = json.loads(checked(DIRECTORY / 'source-marker.json', manifest['marker_sha256']))
    assert marker['layer'] == 'phione-frontier' and marker['editions'] == ['Gen1-4-Normal', 'Gen1-4-Hard']
    assert set(marker['prepared_sha256']) == {'data/scripts/journey_campaign_gates.inc'}
    assert set(manifest['editions']) == set(EDITIONS)
    atlas = json.loads((ROOT / 'mods/hoenn/atlas-route-pruning/validation.json').read_bytes())
    ranges = atlas['compiled_ranges']
    assert manifest['atlas_offsets'].keys() == ranges.keys()
    results = {}
    for edition in EDITIONS:
        stem = f'Pokemon-Journey-Gen1-4-{edition}'
        name = stem + '.gba'
        row = manifest['editions'][edition]
        assert row['base_sha256'] == profiles[name]['rom_sha256']
        base = checked(games / name, row['base_sha256'])
        patch = checked(DIRECTORY / (stem + '.bps'), row['patch_sha256'])
        rom = apply(patch, base)
        assert len(rom) == len(base) and sha(rom) == row['rom_sha256']
        for symbol, reference in ranges.items():
            start = manifest['atlas_offsets'][symbol]
            size = reference['size']
            assert 0 <= start <= len(rom) - size
            assert sha(rom[start:start + size]) == reference['sha256'], (edition, symbol)
        for zoom in (1, 2):
            filename = f'atlas-{edition}-{zoom}x.png'
            checked(DIRECTORY / filename, row['atlas_png_sha256'][filename])
        offset = manifest['rules_offset']
        assert rom[0xa0:0xbe] == base[0xa0:0xbe]
        assert rom[offset:offset + 4] == struct.pack('<HBB', 493, edition == 'Hard', 0)
        normalized = bytearray(rom)
        normalized[0xa0:0xbe] = bytes.fromhex(manifest['compiled_header_hex'])
        normalized[offset:offset + 4] = struct.pack('<HBB', 1025, 1, 0)
        assert sha(normalized) == manifest['compiled_rom_sha256']
        verify_native(checked(DIRECTORY / (edition + '.zip'), row['native_zip_sha256']),
                      edition, row['rom_sha256'], manifest['elf_sha256'])
        results[name] = rom
    for name, rom in results.items():
        (games / name).write_bytes(rom)
    return {**profiles, **{name: {**profiles[name], 'rom_sha256': sha(rom)} for name, rom in results.items()}}
