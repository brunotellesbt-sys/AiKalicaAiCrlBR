"""Compare all physical maps and replay the #175 sea/land arrivals on the common cartridge."""
import argparse
import csv
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from lavender_campanha import Fields, HERE, REGISTRY, ROOT
PROOF = HERE.parent / 'provas-ia2-gen1-4/acessos-dirigidos'
sys.path[:0] = [str(PROOF), str(REGISTRY.parent)]
from auditar_rom import index
from repetir import exercise, Field, FIELD


def check(library, parent_path, cartridge, edition, v11=False):
    parent, raw = parent_path.read_bytes(), cartridge.read_bytes()
    name = 'gen1-4-campaign-v11' if v11 else 'gen1-4-lavender-campaign'
    pack = ROOT / 'mods/hoenn' / name / 'validation.json'
    record = json.loads(pack.read_bytes())[edition]
    assert sha256(parent).hexdigest() == record['parent_sha256']
    assert sha256(raw).hexdigest() == record['rom_sha256']
    if v11:
        # Include the approved chamber warps and four decorated interiors in the baseline.
        from build_gen1_4_rival_team_fix import apply_release
        rooms = json.loads((ROOT / 'mods/hoenn/gen1-4-fiery-victory/interiores.json').read_bytes())[edition]
        parent = apply_release(parent, 'gen1-4-fiery-victory', rooms['patch'],
                               rooms['patch_sha256'], rooms['rom_sha256'])
    view = Fields(raw)
    with REGISTRY.open() as stream:
        regs = list(csv.DictReader(stream, delimiter='\t'))
    old, new = index(parent, regs, 0x1516c90), index(raw, regs, 0x1516c90)
    assert len(old) == len(new) == 2047 and old.keys() == new.keys()
    changed = []
    preview = json.loads((HERE / 'resultados.json').read_bytes())[edition]['lavender']['mapas']
    for key in old:
        assert old[key][1:3] == new[key][1:3], key  # Connections and fixed warps.
        if old[key][0] != new[key][0]:
            name = view.names[key]
            assert not v11 and name in preview, name
            changed.append(name)
    core = ctypes.CDLL(str(library.resolve()))
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    seed = HERE.parent / f'provas-ia2-gen1-4/24-insignias/{edition.lower()}-24-insignias.sav'
    trips = {}
    for case in json.loads((PROOF / 'percursos.json').read_bytes()):
        if case['map_id'] != 'MAP_FOUR_ISLAND':
            continue
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            run = Field(core, cartridge, seed, folder, FIELD)
            try:
                trips[case['tipo']] = exercise(run, case, folder, dict(
                    edicao=edition, versao='integrada', rom_sha256=record['rom_sha256'],
                    bateria_sha256=sha256(seed.read_bytes()).hexdigest()))
            finally:
                core.stop()
    assert len(trips) == 2
    return dict(rom_sha256=record['rom_sha256'], mapas=len(new), terrenos_alterados=sorted(changed), ilha=trips)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('edition', choices=['Normal', 'Hard'])
    for name in ('library', 'public', 'rom', 'report'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--campanha-v11', action='store_true')
    args = parser.parse_args()
    report = check(args.library, args.public, args.rom, args.edition, args.campanha_v11)
    args.report.write_text(json.dumps(report, indent=2) + '\n')
