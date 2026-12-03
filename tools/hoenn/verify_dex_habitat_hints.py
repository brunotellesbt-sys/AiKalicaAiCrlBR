"""Rebuild the two IA 5 ROMs from the Phione delivery and verify their evidence."""
import argparse
import csv
import hashlib
from io import BytesIO
import json
from pathlib import Path
import tempfile
from zipfile import ZipFile

from PIL import Image

from validate_dex_habitat_hints import EXPECTED
from verify_atlas_route_pruning import apply
from verify_phione_egg import verify as verify_phione

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / 'mods/hoenn/dex-habitat-hints'


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def check_caption(image):
    with Image.open(BytesIO(image)) as shot:
        assert shot.size == (240, 160)
        text = shot.convert('L').crop((8, 136, 232, 160)).point(lambda x: 255 if x > 150 else 0)
        assert text.crop((0, 0, 224, 12)).getbbox()
        assert text.crop((0, 12, 224, 22)).getbbox()
        assert not text.crop((0, 22, 224, 24)).getbbox(), 'The last line touches the screen edge'


def check_proofs(archive, row, species, *, daycare_dir='creche/', world_dir='mundo'):
    def record(name):
        data = json.loads(archive.read(name))
        assert data['rom_sha256'] == row['rom_sha256'], name
        return data

    area = record('area/area.json')
    assert area['fases'] == [[k, h, min((k + h) // 6, 2)] for k in range(9) for h in range(9)]
    assert {int(n) for n in area['entradas']} == set(EXPECTED)
    for n, caption in EXPECTED.items():
        text = area['entradas'][str(n)]
        assert text['texto'] == caption and 0 < text['largura_px'] <= 224
        assert text['marcadores'] == int(n != 489) and text['zoom'] == (n != 489)
        check_caption(archive.read(f'area/area-{n}.png'))
        if text['zoom']:
            check_caption(archive.read(f'area/zoom-{n}.png'))
    world = record(f'{world_dir}/mundo.json')
    assert world['especies_auditadas'] == 1025 and world['marcadores_phione'] == 0 and world['marcadores_manaphy'] == 1
    for case in ('forward', 'reverse', 'negative'):
        prefix = f'{daycare_dir}{case}/'
        result = record(prefix + 'resultado.json')
        assert result['caso'] == case
        if case == 'negative':
            assert result['compatibilidade_nativa'] == 0 and result['passos_sem_ovo'] >= 4096
        else:
            assert result['passos_ate_receber_ovo'] > 0 and result['passos_ate_eclosao'] > 0
            for name in ('egg.sav', 'hatched.sav'):
                assert len(archive.read(prefix + name)) == 131072
    timing = record('tempo/resultado.json')
    assert timing['save_sha256'] == digest(archive.read(f'{daycare_dir}forward/egg.sav'))
    assert timing['quadros'] > 0 and timing['segundos_sem_limite'] > 0 and timing['velocidade_texto'] == 'FAST'
    for case, expected in {'entrada-mt-moon': (231, 343), 'fossil-mt-moon': (231, 343),
                           'fiery-path': (246,), 'sevii-novo': (206, 403)}.items():
        route = record(f'campanha/{case}/percurso.json')
        assert route['especie'] in expected and route['especie'] in route['especies_censo']
        assert not route['encontro_forcado'] and route['texto'] == 'FAST'
        if case == 'sevii-novo':
            assert route['jogo_novo'] and route['inicial'] == 1 and route['insignias']['total'] == 0
        else:
            assert digest((ROOT / route['save']).read_bytes()) == route['save_sha256']
    shore = record('campanha/celadon-pos-erika/percurso.json')
    assert shore['insignias']['kanto'] == 3 and shore['especie'] == 283
    assert shore['posicao_margem'] == [25, 24] and shore['vara_preparada_na_margem'] and not shore['surf']
    assert digest((ROOT / shore['save']).read_bytes()) == shore['save_sha256']
    assert len(archive.read('campanha/celadon-pos-erika/margem-sem-preparo.sav')) == 131072
    chambers = json.loads(archive.read('camaras/legendary-chambers-native.json'))
    assert chambers['artifact_sha256']['pokeemerald.gba'] == row['rom_sha256']
    fixed_rooms = {int(s['dex']) for s in species if 'MAP_JOURNEYLEGENDROOM' in s['mapas_analisados']}
    assert {c['national_dex'] for c in chambers['cases']} == fixed_rooms and len(fixed_rooms) == 34
    assert all(c['native_controller_entry_and_return'] for c in chambers['cases'])
    for image in chambers['captures']:
        assert digest(archive.read('camaras/' + image['file'])) == image['sha256']
    special = record('especiais/special-encounters.json')
    assert special['passed'] and special['max_national'] == 493 and special['actual_tv_capture_and_form_ui']
    for case, expected in {'seafloor-6': (153,), 'seafloor-12': (154,),
                           'mirage-mar': (333, 334), 'celadon-pesca': (283,)}.items():
        habitat = record(f'habitats/{case}/acesso.json')
        assert not habitat['encontro_forcado'] and habitat['especie'] in expected
    evolution = record('habitats/evolucao-surskit/item-menu-surskit.json')
    assert evolution['evolved_species'] == 284 and evolution['level'] == 22
    assert evolution['flash_reload_preserves_evolved_species_and_item_quantities']


def verify(output=None):
    manifest = json.loads((PACK / 'validation.json').read_bytes())
    parent = json.loads((PACK.parent / 'phione-egg/validation.json').read_bytes())
    assert manifest['elf_parent_sha256'] == parent['elf_candidate_sha256']
    table = PACK / 'fases-gen1-4.tsv'
    assert digest(table.read_bytes()) == manifest['table_sha256']
    with table.open() as stream:
        species = list(csv.DictReader(stream, delimiter='\t'))
    assert [int(s['dex']) for s in species] == list(range(1, 494))
    assert sum(bool(s['fases_regionais']) for s in species) == 438
    assert sum(s['obtencao_analisada'] == 'local fixo' for s in species) == 54
    assert species[488]['obtencao_analisada'] == 'ovo de Manaphy com Ditto'
    assert set(manifest['editions']) == {'Normal', 'Hard'}
    with tempfile.TemporaryDirectory() as temp:
        staged = Path(temp)
        verify_phione(staged)
        for edition, row in manifest['editions'].items():
            stem = f'Pokemon-Journey-Gen1-4-{edition}-IA5.gba'
            base = (staged / stem).read_bytes()
            assert digest(base) == row['parent_sha256'] == parent['editions'][edition]['rom_sha256']
            patch = (PACK / f'Gen1-4-{edition}.bps').read_bytes()
            assert digest(patch) == row['patch_sha256']
            rom = apply(patch, base)
            assert digest(rom) == row['rom_sha256']
            proofs = PACK / f'provas-{edition}.zip'
            assert digest(proofs.read_bytes()) == row['proof_zip_sha256']
            with ZipFile(proofs) as archive:
                check_proofs(archive, row, species)
            if output is not None:
                output.mkdir(parents=True, exist_ok=True)
                destination = output / stem
                if destination.exists() and digest(destination.read_bytes()) != row['rom_sha256']:
                    raise FileExistsError(destination)
                with tempfile.NamedTemporaryFile(dir=output, delete=False) as f:
                    f.write(rom)
                Path(f.name).replace(destination)
            print('Pokédex', edition, row['rom_sha256'])


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--output', type=Path)
    verify(cli.parse_args().output)
