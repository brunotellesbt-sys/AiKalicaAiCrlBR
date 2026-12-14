"""Count the native AREA rows and navigate all 131 markers in both directions."""
import ctypes
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'Aqui/ia5-camaras-e-treino/area'))
from verificar import AREA, FISH, FIELD, Run, Services, census, digest, locations, visit


def run(ed, parent, rom, library, output):
    out = output / ed
    out.mkdir(exist_ok=True, parents=True)
    core = ctypes.CDLL(str(library.resolve()))
    core.image.restype = ctypes.c_void_p
    seed = ROOT / f'Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav'
    meta = json.loads((ROOT / 'mods/hoenn/gen1-4-lavender-lunar/manifest.json').read_bytes())[ed]
    data, original = rom.read_bytes(), parent.read_bytes()
    assert digest(data) == meta['rom_sha256'] and digest(original) == meta['parent_sha256']
    rows = locations(data[AREA])
    report = dict(rom=digest(data), seed=digest(seed.read_bytes()), menus={})
    with TemporaryDirectory() as folder:
        tmp = Path(folder)
        before = census(core, parent, seed, tmp, locations(original[AREA]))
        game = Run(core, rom, seed, tmp, FIELD)
        try:
            svc = Services(game)
            counts = [svc.native(0x0817A0F8, n) for n in range(1, 494)]
            assert counts == [count + (n in FISH) for n, count in enumerate(before, 1)]
            assert counts == list(map(len, rows.values()))
            report['counts'] = counts
        finally:
            core.stop()
        for n in (*FISH, 320, 385, 386, 488, 491, 492):
            case = visit(core, rom, seed, tmp, n, rows[n], 'v13', out)
            if n in FISH:
                assert rows[n][-1] == (0x6006, 99, 35)
                assert case['paginas'] == [32, 32, 32, 32, 3]
                assert case['passos_zoom'] == 262 and case['centros_conferidos'] == 131
            report['menus'][n] = case
            print(ed, n, case['paginas'], flush=True)
    (out / 'dex.json').write_text(json.dumps(report) + '\n')


if __name__ == '__main__':
    ed, parent, rom, library, output = sys.argv[1:]
    run(ed, Path(parent), Path(rom), Path(library), Path(output))
