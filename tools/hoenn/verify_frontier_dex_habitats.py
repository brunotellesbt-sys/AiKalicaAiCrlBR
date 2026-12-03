"""Rebuild both private Gen 1–4 Pokédex candidates on the integrated Frontier release."""
import argparse
import csv
from io import BytesIO
import json
from pathlib import Path
import struct
import tempfile
from zipfile import ZipFile

from validate_route1_dex_phases import EARLY, LATE, SAVES
from verify_dex_habitat_hints import PACK as PREVIOUS_DEX, check_proofs, digest
from verify_phione_egg import arena_rom
from verify_phione_frontier import DIRECTORY as FRONTIER, verify_native
from verify_atlas_route_pruning import apply

PACK = FRONTIER.parent / 'frontier-dex-habitats'


def check_route1(proof, rom_hash):
    data = json.loads(proof.read('rota1/rota1.json'))
    assert data['rom_sha256'] == rom_hash and data['texto'] == 'FAST'
    early, late = data['encontros']
    for row, (name, expected), count, total, phase, allowed in (
        (early, EARLY, 0, 0, 0, (21, 427)), (late, LATE, 8, 24, 2, (22, 428))
    ):
        assert row['save'] == name and row['save_sha256'] == digest((SAVES / name).read_bytes()) == expected
        assert row['insignias'] == dict(kanto=count, hoenn=count, total=total, fase=phase)
        assert row['heroi_gravado'] == row['heroi_nativo'] == (1 if name == EARLY[0] else 3)
        folder = 'rota1/' + row['ponto']
        assert digest(proof.read(folder + '/rota1.sav')) == row['save_na_rota_sha256']
        assert row['mapa_encontro'] == 'Route1_Frlg'
        assert {battle['especie'] for battle in row['especies_observadas']} == set(allowed)
        for battle in row['especies_observadas']:
            assert battle['especie'] in battle['especies_censo'] and not battle['flags_batalha'] & (1 << 3)
            assert battle['mapa_encontro'] == 'Route1_Frlg' and 1 <= battle['tentativa'] <= 32
            assert proof.read(f"{folder}/encontro-{battle['especie']}.png").startswith(b'\x89PNG')


def rebuild(edition, manifest, parent):
    row = manifest['editions'][edition]
    old = parent['editions'][edition]
    arena = arena_rom(edition)
    assert digest(arena) == old['base_sha256']
    parent_patch = (FRONTIER / f'Pokemon-Journey-Gen1-4-{edition}.bps').read_bytes()
    assert digest(parent_patch) == old['patch_sha256']
    rom = apply(parent_patch, arena)
    assert digest(rom) == old['rom_sha256'] == row['parent_sha256']
    patch = (PACK / f'{edition}.bps').read_bytes()
    assert digest(patch) == row['patch_sha256']
    combined = apply(patch, rom)
    assert len(combined) == len(rom) == 32 * 1024 * 1024 and combined[0xa0:0xbe] == rom[0xa0:0xbe]
    assert digest(combined) == row['rom_sha256']
    rules = manifest['rules_offset']
    assert combined[rules:rules + 4] == struct.pack('<HBB', 493, edition == 'Hard', 0)
    normalized = bytearray(combined)
    normalized[0xa0:0xbe] = bytes.fromhex(parent['compiled_header_hex'])
    normalized[rules:rules + 4] = struct.pack('<HBB', 1025, 1, 0)
    assert digest(normalized) == manifest['compiled_rom_sha256']
    atlas = json.loads((PACK.parent / 'atlas-route-pruning/validation.json').read_bytes())['compiled_ranges']
    assert manifest['atlas_offsets'].keys() == atlas.keys()
    for symbol, reference in atlas.items():
        start = manifest['atlas_offsets'][symbol]
        assert digest(combined[start:start + reference['size']]) == reference['sha256'], symbol
    return combined


def verify(output=None):
    manifest = json.loads((PACK / 'validation.json').read_bytes())
    parent = json.loads((FRONTIER / 'validation.json').read_bytes())
    prior = json.loads((PREVIOUS_DEX / 'validation.json').read_bytes())
    assert manifest['parent_elf_sha256'] == parent['elf_sha256']
    assert manifest['source_markers'] == {
        'phione-frontier': parent['marker_sha256'],
        'dex-habitat-hints': digest((json.dumps(prior['source'], indent=2) + '\n').encode())
    }
    table = PREVIOUS_DEX / 'fases-gen1-4.tsv'
    assert digest(table.read_bytes()) == prior['table_sha256'] == manifest['table_sha256']
    with table.open() as stream:
        species = list(csv.DictReader(stream, delimiter='\t'))
    assert set(manifest['editions']) == {'Normal', 'Hard'}
    exports = {}
    for edition, row in manifest['editions'].items():
        combined = rebuild(edition, manifest, parent)
        bundle = (PACK / f'{edition}.zip').read_bytes()
        assert digest(bundle) == row['proof_zip_sha256']
        verify_native(bundle, edition, row['rom_sha256'], manifest['elf_sha256'])
        with ZipFile(BytesIO(bundle)) as proof:
            check_proofs(proof, row, species, daycare_dir='', world_dir='world')
            check_route1(proof, row['rom_sha256'])
            browser = json.loads(proof.read('chromium/boot.json'))
            assert browser['edition'] == edition and browser['sha'] == row['rom_sha256']
            assert browser['nome'] == f"Local-{row['rom_sha256']}.gba"
            assert browser['frames'] >= 360 and browser['estado'] > 1000
        print(edition, row['rom_sha256'])
        if output is not None:
            path = output / f'Pokemon-Journey-Gen1-4-{edition}.gba'
            if path.exists() and digest(path.read_bytes()) != row['rom_sha256']:
                raise FileExistsError(path)
            exports[path] = combined
    for path, rom in exports.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
            tmp.write(rom)
        Path(tmp.name).replace(path)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--output', type=Path)
    verify(cli.parse_args().output)
