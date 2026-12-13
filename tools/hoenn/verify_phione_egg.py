"""Verify the two private Phione candidates and optionally export them for mGBA."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
from zipfile import ZipFile

from verify_atlas_route_pruning import apply

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / 'mods/hoenn/phione-egg'
PARENTS = ('atlas-route-pruning', 'pwt-complete-rosters', 'sootopolis-rescue',
           'titan-story', 'crossover-badges', 'pwt-arena-positions')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def arena_rom(edition):
    stem = 'Pokemon-Journey-Gen1-4-' + edition
    rom = (ROOT / 'mods/hoenn/versions' / (stem + '.gba')).read_bytes()
    for layer in PARENTS:
        patches = sorted((PACK.parent / layer).glob(stem + '*.bps'))
        if len(patches) != 1:
            raise ValueError(f'Expected one {edition} patch in {layer}')
        rom = apply(patches[0].read_bytes(), rom)
    return rom


def verify(output=None):
    info = json.loads((PACK / 'validation.json').read_bytes())
    parent = json.loads((PACK.parent / PARENTS[-1] / 'validation.json').read_bytes())
    assert info['elf_parent_sha256'] == parent['elf_sha256']
    assert set(info['editions']) == {'Normal', 'Hard'}
    for edition, row in info['editions'].items():
        stem = 'Pokemon-Journey-Gen1-4-' + edition
        rom = arena_rom(edition)
        assert sha(rom) == row['parent_sha256'] == parent['editions'][stem + '.gba']['rom_sha256']
        patch = (PACK / ('Gen1-4-' + edition + '.bps')).read_bytes()
        assert sha(patch) == row['patch_sha256']
        rom = apply(patch, rom)
        assert sha(rom) == row['rom_sha256']
        proofs = PACK / ('provas-' + edition + '.zip')
        assert sha(proofs.read_bytes()) == row['proof_zip_sha256']
        with ZipFile(proofs) as z:
            world = json.loads(z.read('mundo/mundo.json'))
            assert world['rom_sha256'] == row['rom_sha256']
            assert world['marcadores_phione'] == 0 and world['marcadores_manaphy'] == 1
            nature = json.loads(z.read('ecologia/acesso.json'))
            assert nature == row['nature'] and nature['rom_sha256'] == row['rom_sha256']
            assert nature['especie'] in (152, 153, 154) and not nature['encontro_forcado']
            campaign = {'kanto-1': 0} if edition == 'Normal' else {'hoenn-103': 0, 'hoenn-116': 1}
            stages = {'seafloor-6': (6, 153), 'seafloor-12': (12, 154)}
            assert set(row['habitats']) == {'celadon', 'celadon-pesca', 'ilha-miragem', 'mirage-mar',
                                           'evolucao-surskit', *campaign, *stages}
            for case, result in row['habitats'].items():
                filename = 'item-menu-surskit.json' if case == 'evolucao-surskit' else 'acesso.json'
                assert result == json.loads(z.read('habitats/' + case + '/' + filename))
                assert result['rom_sha256'] == row['rom_sha256']
                if case in campaign:
                    assert result['insignias'] == campaign[case] and result['especie'] in result['especies_censo']
                if case in stages:
                    assert (result['insignias_regionais_preparadas'], result['especie']) == stages[case]
                if case != 'evolucao-surskit':
                    assert result['encontro_forcado'] is False
            assert row['habitats']['celadon']['especie'] == 283
            fishing = row['habitats']['celadon-pesca']
            assert fishing['especie'] == 283 and fishing['item'] == 'OLD_ROD' and fishing['surf'] is False
            assert row['habitats']['ilha-miragem']['especie'] in (333, 334)
            shore = row['habitats']['mirage-mar']
            assert shore['especie'] in (333, 334) and shore['desembarcou']
            evolution = row['habitats']['evolucao-surskit']
            assert evolution['evolved_species'] == 284 and evolution['level'] == 22
            assert evolution['animation_completed'] and evolution['flash_reload_preserves_evolved_species_and_item_quantities']
            for case in ('forward', 'reverse', 'negative'):
                prefix = 'creche/' + case + '/'
                result = json.loads(z.read(prefix + 'resultado.json'))
                assert result == row['daycare'][case] and result['rom_sha256'] == row['rom_sha256']
                if case == 'negative':
                    assert result['passos_sem_ovo'] >= 4096 and result['compatibilidade_nativa'] == 0
                else:
                    assert result['passos_ate_eclosao'] > 0 and result['passos_ate_receber_ovo'] > 0
                    for name in ('initial.sav', 'egg.sav', 'hatched.sav'):
                        assert len(z.read(prefix + name)) == 131072
        if output is not None:
            output.mkdir(parents=True, exist_ok=True)
            destination = output / (stem + '-IA5.gba')
            if destination.exists() and sha(destination.read_bytes()) != row['rom_sha256']:
                raise FileExistsError(destination)
            with tempfile.NamedTemporaryFile(dir=output, delete=False) as temporary:
                temporary.write(rom)
            Path(temporary.name).replace(destination)
        print(edition, row['rom_sha256'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    verify(parser.parse_args().output)
