"""Validate the frozen build inputs and playable downloads independently."""
import hashlib
import json
from pathlib import Path

CURRENT = 'mods/hoenn/gen1-4-foz/manifest.json'


def before_estuary(root, edition):
    """Reabrir os bytes exatos do #263 para os testes históricos da costa."""
    from runpy import run_path
    data = (root / 'roms' / f'Pokemon-Journey-Gen1-4-{edition}.gba').read_bytes()
    if CURRENT == 'mods/hoenn/gen1-4-foz/manifest.json':
        return run_path(str(root / 'mods/hoenn/gen1-4-foz/montar.py'))['parent'](data, edition)
    return data


def require_sums(folder, hashes):
    expected = ''.join(f'{sha}  {name}\n' for name, sha in hashes.items())
    if (folder / 'SHA256SUMS').read_bytes() != expected.encode():
        raise ValueError(f'Confira {folder}/SHA256SUMS')


def verify_downloads(root, variants):
    bases = {row['file']: row['sha256'] for row in variants}
    require_sums(root / 'mods/hoenn/versions', bases)
    downloads = root / 'roms'
    current = json.loads((root / CURRENT).read_bytes())
    expected = bases.copy()
    guide = (downloads / 'README.md').read_text()
    for edition in ('Normal', 'Hard'):
        name = f'Pokemon-Journey-Gen1-4-{edition}.gba'
        expected[name] = current[edition]['rom_sha256']
        if not any(name in line and expected[name][:8] in line for line in guide.splitlines()):
            raise ValueError(f'Confira a versão de {edition} em roms/README.md')
    if {p.name for p in downloads.glob('*.gba')} != set(expected):
        raise ValueError('Confira as quatro edições de roms/')
    for name, sha in expected.items():
        with (downloads / name).open('rb') as source:
            if hashlib.file_digest(source, 'sha256').hexdigest() != sha:
                raise ValueError(f'ROM desatualizada em roms/{name}')
    require_sums(downloads, expected)


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[2]
    verify_downloads(root, json.loads((root / 'mods/hoenn/versions/versions.json').read_bytes())['variants'])
    print('ROMs da pasta roms/ e somas das bases conferidas.')
