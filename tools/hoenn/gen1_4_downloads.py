"""Validate the frozen build inputs and playable downloads independently."""
import hashlib
import json
from pathlib import Path
from runpy import run_path

# O player aplica as etapas nesta ordem. Os testes históricos desfazem
# apenas as que vieram depois da versão em que cada prova foi gravada.
LAYERS = ('gen1-4-lavender-norte', 'gen1-4-recuo', 'gen1-4-estojo',
          'gen1-4-foz', 'gen1-4-camera-114', 'gen1-4-paginas-estojo',
          'gen1-4-guia-insignias', 'gen1-4-porto-celadon', 'gen1-4-atlas-oeste',
          'gen1-4-margens', 'gen1-4-patio-celadon', 'gen1-4-mata-celadon', 'gen1-4-abertura',
          'gen1-4-pallet-lago', 'gen1-4-sem-bases', 'gen1-4-sem-ledges', 'gen1-4-praias', 'gen1-4-encontros', 'gen1-4-repel', 'gen1-4-portos-vara', 'gen1-4-fire-emerald', 'gen1-4-wally', 'gen1-4-atlas-petalburg', 'gen1-4-costa-lavender', 'gen1-4-mar-aberto', 'gen1-4-sea31', 'gen1-4-nadador', 'gen1-4-ilhotas', 'gen1-4-praias-ilhotas', 'gen1-4-encosta', 'gen1-4-rotas-surf', 'gen1-4-surf-122-sevii', 'gen1-4-ciclismo', 'gen1-4-saida-104', 'gen1-4-margens-naturais', 'gen1-4-encostas-mata', 'gen1-4-saidas-surf', 'gen1-4-ilha1', 'gen1-4-trava-celadon', 'gen1-4-mart-pallet', 'gen1-4-divisas-mar', 'gen1-4-dialogos-ingles', 'gen1-4-acabamento-portos', 'gen1-4-ilha5', 'gen1-4-porto-ilha', 'gen1-4-agua-ilha5', 'gen1-4-surf-ilha2', 'gen1-4-water-path-original', 'gen1-4-moradias', 'gen1-4-telhados', 'gen1-4-praia-dewford', 'gen1-4-cerulean-cais', 'gen1-4-ever-grande', 'gen1-4-cobertura', 'gen1-4-curva-cinnabar', 'gen1-4-ilhotas-surf', 'gen1-4-nomes-sevii', 'gen1-4-circuit-town', 'gen1-4-circuit-atlas', 'gen1-4-circuit-servicos', 'gen1-4-electirizer', 'gen1-4-circuit-inicio', 'gen1-4-ginasios', 'gen1-4-circuit-fly', 'gen1-4-circuit-marcador', 'gen1-4-circuit-acabamento',
          'gen1-4-eventos-obrigatorios', 'gen1-4-recifes-sul', 'gen1-4-retorno-mirage', 'gen1-4-pesca', 'gen1-4-sul-hoenn', 'gen1-4-rota90', 'gen1-4-dewford-praia', 'gen1-4-mata-dewford', 'gen1-4-limites-costa', 'gen1-4-mata-lago', 'gen1-4-lendas',
          'gen1-4-reencontro-unico', 'gen1-4-orla14', 'gen1-4-itens-galactic', 'gen1-4-niveis-legado', 'gen1-4-quarto-golpe', 'gen1-4-curvas-surf', 'gen1-4-passagem-segura', 'gen1-4-cameras-376', 'gen1-4-mochila', 'gen1-4-reserva-mochila', 'gen1-4-visao-surf', 'gen1-4-vistas-376', 'gen1-4-duplas-galactic', 'gen1-4-pedras-385', 'gen1-4-familias-385', 'gen1-4-fosseis-hisui', 'gen1-4-area-385', 'gen1-4-inicio-cinnabar', 'gen1-4-mordida', 'gen1-4-mansao', 'gen1-4-surf-403',
          'gen1-4-passagem-fallarbor', 'gen1-4-canal-unico', 'gen1-4-big-map-114', 'gen1-4-costa-36', 'gen1-4-fuchsia-seafoam', 'gen1-4-ponte-vermilion', 'gen1-4-mar-85-94', 'gen1-4-mata-fallarbor')
CURRENT = f'mods/hoenn/{LAYERS[-1]}/manifest.json'


def rom_at_layer(root, edition, layer):
    data = (root / 'roms' / f'Pokemon-Journey-Gen1-4-{edition}.gba').read_bytes()
    for name in reversed(LAYERS[LAYERS.index(layer) + 1:]):
        pack = run_path(str(root / 'mods/hoenn' / name / 'montar.py'))
        data = pack['parent'](data, edition)
    return data


def before_estuary(root, edition):
    """Recuperar a base comum do #263 para as provas das duas fozes."""
    return rom_at_layer(root, edition, 'gen1-4-estojo')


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
