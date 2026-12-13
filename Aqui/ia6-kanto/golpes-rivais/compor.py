"""Verify the #221 rival candidate against #223 and the private #224 map fixture."""
import argparse
import json
from pathlib import Path
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MODS = ROOT / 'mods/hoenn'
RIVALS = MODS / 'gen1-4-rivais-golpes'
METAPOD = MODS / 'gen1-4-golpes-iniciais'
MOON = ROOT / 'Aqui/provas-gen1-4/ia4/lavender/transferencia'
sys.path[:0] = [str(RIVALS), str(METAPOD), str(MOON)]
from montar_rivais import attach, compile_code, apply, sha
from iniciais import fix
from transferir import attach as transfer, BEACH
from costa_teste import fixture
from margem import fixture_chart

EXPECTED = {
    'Normal': '2c6da8fdd22f6ef810f40c1fe11c5520f4985e326ec4df14cbb5f9504700b125',
    'Hard': '96be9e3d91d63db50cce1595fcf30f6e1ab9c6ef88d1f5cc879d80be650d67d1',
}


def combine(source, ed, code):
    record = json.loads((RIVALS / 'manifest.json').read_bytes())[ed]
    assert sha(source) == record['parent_sha256']
    patch = (RIVALS / f'{ed}.bps').read_bytes()
    assert sha(patch) == record['bps_sha256']
    result = apply(patch, source)
    assert result == attach(source, code) and sha(result) == record['rom_sha256']
    corrected = apply((METAPOD / f'{ed}.bps').read_bytes(), source)
    assert corrected == fix(source)
    assert fix(result) == attach(corrected, code)

    def moon(raw):
        with ZipFile(ROOT / 'Aqui/provas-gen1-4/ia3/lua/provas.zip') as archive:
            coast = fixture(raw, beach=BEACH)
            fixture_chart(coast, archive, ed)
            return transfer(coast)

    beach = moon(source)
    assert sha(beach) == EXPECTED[ed]
    combined = fix(moon(result))
    assert combined == moon(fix(result)) == attach(fix(beach), code)
    return combined


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Execute sem -O.')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('base221', type=Path)
    p.add_argument('out', type=Path)
    args = p.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    if any(args.out.iterdir()):
        p.error('Use uma pasta vazia')
    code = compile_code()
    for ed in EXPECTED:
        name = f'Pokemon-Journey-Gen1-4-{ed}.gba'
        data = combine((args.base221 / name).read_bytes(), ed, code)
        print(ed, sha(data))
        (args.out / name).write_bytes(data)
