"""Bundle the survey, navigation, donor blocks and the four original v12 art arrays."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'tools/hoenn'))
from atlas_surf_truth import array_values
from prepare_lunar_beach import MOON, V12_MARKER


def bundle(source, header, folder, output):
    marker = (source/'.journey-surf-pilots').read_bytes()
    assert sha256(marker).hexdigest() == V12_MARKER
    inputs = {'.journey-surf-pilots': marker,
              'Cave01.bin': (source/'data/layouts/JourneyAtlasCave01/map.bin').read_bytes()}
    for name, digest in json.loads(marker)['art_sha256'].items():
        values = array_values(header, name)
        fmt = 'H' if name in ('sWorldTilemap', 'sWorldPalette') else 'B'
        data = struct.pack(f'<{len(values)}{fmt}', *values)
        assert sha256(data).hexdigest() == digest
        inputs[f'v12/{name}.bin'] = data

    template = (source/'pokeemerald.gba').read_bytes()
    for ed in ('Normal', 'Hard'):
        run = json.loads((folder/ed/'percurso.json').read_bytes())
        assert sha256(template).hexdigest() == run['template']
        block = run['blocks'][MOON]
        start = block['offset']
        data = template[start:start+block['size']]
        assert sha256(data).hexdigest() == block['sha256']
        assert data == (source/f'data/layouts/{MOON}/map.bin').read_bytes()
        inputs['praia.bin'] = data

    for p in folder.rglob('*'):
        if p.is_file():
            assert not p.is_symlink() and p.suffix not in ('.gba', '.elf')
            inputs[p.relative_to(folder).as_posix()] = p.read_bytes()
    with ZipFile(output, 'x') as archive:
        for name, raw in sorted(inputs.items()):
            archive.writestr(ZipInfo(name), raw, compress_type=ZIP_DEFLATED, compresslevel=9)
    print(len(inputs), sha256(output.read_bytes()).hexdigest())


if __name__ == '__main__':
    source, header, folder, output = map(Path, sys.argv[1:])
    bundle(source, header.read_text(), folder, output)
