"""Collect the two mGBA runs, preserving distinct folders and every actual battery."""
import json
from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED


def archive(destination, doors, surf, dex):
    with ZipFile(destination, 'x') as z:
        for ed in ('Normal', 'Hard'):
            for section, root in [('portas', doors), ('surf', surf), ('dex', dex)]:
                folder = root / ed
                summary = {'portas': 'portas.json', 'surf': 'percurso.json', 'dex': 'dex.json'}[section]
                report = json.loads((folder / summary).read_bytes())
                if section == 'portas':
                    rom = report['rom']
                assert report['rom'] == rom
                for path in sorted(folder.iterdir()):
                    assert path.suffix in ('.json', '.png', '.sav') and 'error' not in path.name
                    info = ZipInfo(f'{ed}/{section}/{path.name}')
                    z.writestr(info, path.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9)


if __name__ == '__main__':
    archive(*map(Path, sys.argv[1:]))
