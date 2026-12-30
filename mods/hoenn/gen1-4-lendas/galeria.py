"""Reúne capturas originais da mesma cena nas duas edições e gera os pares #317."""

from pathlib import Path
from subprocess import run
from zipfile import ZipFile, ZIP_DEFLATED
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GALLERY = ROOT / 'docs/design/lendas'
# The same base frame can serve more than one visit to a character.
GROUPS = {
    'sino': ['pier-1', 'amalia-10', 'keeper-1'],
    'resgate': ['amalia_2-1', 'amalia_2-11', 'amalia_3-2'],
    'corrida': ['race-0', 'prints-5', 'plate-15'],
    'atlas': ['lia-0', 'uxie-1', 'mesprit-1', 'azelf-1', 'lia_2-2'],
    'enseada': ['artist-2', 'sketch-5', 'artist_retry-4'],
    'laboratorio': ['archive-4', 'trap-2'],
    'finais': ['sailor_retry-3', 'lookout_2-0'],
    'pulso': ['signal-3'],
}


def main(result):
    (HERE / 'provas').mkdir(exist_ok=True)
    for ed in ('Normal', 'Hard'):
        folder = result / ed
        with ZipFile(HERE / 'provas' / f'{ed}.zip', 'w', ZIP_DEFLATED) as z:
            for name in ('teste.json', 'corda.sav', 'desfechos.sav'):
                z.write(folder / name, name)
            for file in sorted(folder.glob('*.png')):
                if file.name != 'sheet.png':
                    z.write(file, 'originais/' + file.name)
    folder = result / 'Normal'
    for group, frames in GROUPS.items():
        args = []
        for frame in frames:
            tag = frame.split('-')[0].split('_')[0]
            source = 'signal-base-3' if tag == 'signal' else tag + '-antes'
            args.extend(['--par', folder / (source + '.png'), folder / (frame + '.png')])
        run(
            [sys.executable, ROOT / 'tools/antes_depois.py', GALLERY / (group + '.png'), *args],
            check=True,
        )


if __name__ == '__main__':
    main(Path(sys.argv[1]))
