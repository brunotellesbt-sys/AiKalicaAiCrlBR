"""Apply the authenticated #170 shop to the coastal #169 campaign and replay its controls."""
import argparse
import ctypes
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / 'tools/unova'), str(ROOT / 'mods/hoenn/porygon-prayer')]
from bps import apply
from test_native import Run

SAVES = ROOT / 'Aqui/provas-ia2-gen1-4'


def digest(raw):
    return sha256(raw).hexdigest()


def compose(edition, public, coast, package):
    signed = json.loads((HERE / 'dewford.json').read_bytes())[edition]
    if digest(public) != signed['publico'] or digest(coast) != signed['costa']:
        raise ValueError('A campanha pública ou a costa não corresponde à edição')
    patch = (package / (edition + '.bps')).read_bytes()
    if digest(patch) != signed['bps_170']:
        raise ValueError('BPS de Dewford desconhecido')
    shop = apply(patch, public)
    if digest(shop) != signed['candidata_170']:
        raise ValueError('A candidata do #170 diverge da entrega da IA 5')

    # The entry script can be referenced by objects stored in old saves.
    # Both input patches must preserve the entire reserved area of the other layer.
    output = bytearray(coast)
    for start, end in ((0x3f2bd6, 0x3f2bdb), (0x1ff1800, 0x1ff2000)):
        if coast[start:end] != public[start:end]:
            raise ValueError(f'Conflito na reserva de Dewford em {start:#x}')
        output[start:end] = shop[start:end]
    expected = ((0, 0x3f2bd6), (0x3f2bdb, 0x1ff1800), (0x1ff2000, len(public)))
    if any(public[a:b] != shop[a:b] for a, b in expected):
        raise ValueError('O patch de Dewford altera dados fora dos dois intervalos')
    if digest(output) != signed['integrada']:
        raise ValueError('Falha na reprodução da candidata comum')
    return output


def test_shop(edition, rom, package, library):
    # Use the exact IA 5 test cases, including the full walk from the port.
    spec = importlib.util.spec_from_file_location('dewford_counter', package / 'test_counter.py')
    counter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(counter)
    core = ctypes.CDLL(str(library.resolve()))
    core.image.restype = ctypes.c_void_p
    save = SAVES / f'24-insignias/{edition.lower()}-24-insignias.sav'
    port = SAVES / f'frontier-campanha/{edition.lower()}-chegada-dewford.sav'
    with TemporaryDirectory() as directory:
        work = Path(directory)
        run = Run(core, rom, save, work, field_callback=0x081a7a31)
        try:
            result = counter.CounterTest(run).run_case(work)
        finally:
            core.stop()
        run = Run(core, rom, port, work, field_callback=0x081a7a31)
        try:
            result['porto_ate_balcao'] = counter.CounterTest(run).from_harbor()
        finally:
            core.stop()
    result['rom_sha256'] = digest(rom.read_bytes())
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('edition', choices=('Normal', 'Hard'))
    for name in ('public', 'coast', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--pacote', type=Path, default=ROOT / 'mods/hoenn/gen1-4-dewford-training')
    parser.add_argument('--mgba', type=Path, help='Executar o teste do balcão e gravar o JSON ao lado da ROM')
    args = parser.parse_args()
    result = compose(args.edition, args.public.read_bytes(), args.coast.read_bytes(), args.pacote)
    with args.output.open('xb') as out:
        out.write(result)
    if args.mgba:
        report = test_shop(args.edition, args.output, args.pacote, args.mgba)
        args.output.with_suffix('.json').write_text(json.dumps(report, indent=2) + '\n')
    print(digest(result), args.output)
