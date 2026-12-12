"""Replay the 13 native reports on one authenticated v11 cartridge."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from build import HERE, ROOT, apply_release, checked, manifest, migrate, prepare, repair_teams

INTEGRATION = ROOT / 'Aqui/integracao-ia1-pos-166'
ROOMS = ROOT / 'Aqui/provas-gen1-4/ia4/camaras'
COAST = HERE.parent / 'gen1-4-atlas-campaign'


def historical(public, edition):
    # Reproduce the overwritten Porygon variable in an isolated #174 battery.
    coast = manifest('atlas-reef-seams')['campaign'][edition]
    base = apply_release(public, 'atlas-reef-seams', coast['patch'], coast['patch_sha256'], coast['sha256'])
    circuit = manifest('gen1-4-third-rival')['editions'][edition]
    checked(base, circuit['input_sha256'], '#174 input')
    return apply_release(base, 'gen1-4-third-rival', circuit['patch'],
                         circuit['patch_sha256'], circuit['output_sha256'])


def replay(edition, parent, bridge, folder, out):
    ref = manifest(HERE.name)[edition]
    public = checked(parent.read_bytes(), ref['parent_sha256'], '#161')
    old, base, rom = [folder / name for name in ('174.gba', '183.gba', 'v11.gba')]
    old.write_bytes(historical(public, edition))
    _, campaign = prepare(public, edition)
    fixed = checked(repair_teams(campaign), ref['campaign_183_sha256'], '#183')
    base.write_bytes(fixed)
    installed = apply_release(public, HERE.name, ref['patch'], ref['patch_sha256'], ref['rom_sha256'])
    if migrate(fixed, edition) != installed:
        raise ValueError('BPS and source build differ')
    rom.write_bytes(installed)

    def run(script, *args):
        subprocess.run([sys.executable, script, *args], cwd=ROOT, check=True)

    legacy = folder / 'legacy.sav'
    run(INTEGRATION / 'campanha_nativa.py', edition, bridge, old, folder / '174.json',
        '--historica', '--exportar-legado', legacy)
    result = {}

    def check(key, script, *args, flags=(), report=None):
        target = folder / (key if report else key + '.json')
        run(script, *args, target, *flags)
        data = json.loads((target / report if report else target).read_bytes())
        if data['rom_sha256'] != ref['rom_sha256']:
            raise ValueError(f'Wrong cartridge in {key}')
        result[key] = data

    v11 = ('--campanha-v11',)
    check('area', ROOT / 'Aqui/ia5-camaras-e-treino/lavender/provas.py', edition, base, rom, bridge,
          flags=('--profile', 'v11'))
    check('atlas', INTEGRATION / 'atlas_nativo.py', edition, bridge, rom, flags=('--lavender',))
    check('campanha', INTEGRATION / 'campanha_nativa.py', edition, bridge, rom, flags=('--legado', legacy))
    check('campo', INTEGRATION / 'lavender_campo.py', edition, bridge, rom)
    check('ginasios', INTEGRATION / 'ginasios_nativos.py', bridge, rom)
    check('ilha', INTEGRATION / 'mapas_e_ilha.py', edition, bridge, parent, rom, flags=v11)
    check('ivs', HERE.parent / 'gen1-4-dewford-ivs/test_services.py', edition, rom, bridge, flags=v11)
    check('portos', INTEGRATION / 'portos.py', edition, bridge, rom)
    check('rotas', COAST / 'validate_routes.py', bridge, rom, flags=('--version', '11'))
    check('saves', INTEGRATION / 'resgates_v11.py', edition, bridge, rom)
    check('matt', COAST / 'validate_matt.py', bridge, rom, report='matt.json')
    check('camaras', ROOMS / 'testar.py', edition, parent, rom, bridge, flags=v11, report='resultado.json')
    check('interiores', ROOMS / 'interiores_teste.py', edition, base, rom, bridge, flags=v11, report='resultado.json')
    with out.open('x', encoding='utf-8') as stream:
        stream.write(json.dumps(result, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('edition', choices=('Normal', 'Hard'))
    for key in ('public', 'bridge', 'output'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Native checks require Python assertions')
    with TemporaryDirectory() as temp:
        replay(args.edition, args.public.resolve(), args.bridge.resolve(), Path(temp), args.output)
