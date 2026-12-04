"""Reproduce the joint Gen 1–4 cartridges and their matching ELF references."""
import argparse
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import sys
import tempfile

from elf import TEMPLATE, reference_elf

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parents[2] / 'tools'
sys.path[:0] = [str(TOOLS), str(TOOLS / 'hoenn')]
from prepare_gen1_4_postgame_repairs import LAYOUTS, build as repair_postgame
from unova.bps import apply
from verify_persistent_avatar import verify as prepare_parents


def check(data, expected, label):
    if sha256(data).hexdigest() != expected:
        raise ValueError(f'SHA-256 divergente em {label}')


def build_all(output, parents=None, rebuild=False):
    manifest = json.loads((HERE / 'validation.json').read_bytes())
    template = TEMPLATE.read_bytes()
    check(template, manifest['symbols_sha256'], TEMPLATE.name)
    spec = importlib.util.spec_from_file_location('coast', HERE.parent / 'coastal-frontier/build.py')
    coast = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(coast)
    groups = LAYOUTS['coastal-avatar'].map_groups
    if output.exists():
        raise FileExistsError(f'Escolha uma pasta nova para a saída: {output}')
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as scratch:
        work = Path(scratch)
        if parents is None:
            parents = work / 'parents'
            prepare_parents(parents)
        result = work / 'result'
        result.mkdir()
        for edition, row in manifest['editions'].items():
            name = f'Pokemon-Journey-Gen1-4-{edition}'
            parent = (parents / (name + '.gba')).read_bytes()
            check(parent, row['parent_sha256'], name + ' #150')
            coast.check_layouts(parent, groups, 0x168)
            if rebuild:
                rendered = coast.layer('coastal-camera').rebuild(parent, data_delta=0x168)
                lit = coast.layer('harbor-light').rebuild(rendered)
                check(lit, row['coast_sha256'], 'recifes e portos')
                repaired = repair_postgame(lit, edition, 'coastal-avatar')
                check(repaired, row['postgame_sha256'], 'prisão, S.S. Tidal e praça')
                rom, _ = coast.layer('porygon-prayer').build_on_layout(repaired, groups)
            else:
                patch = (HERE / (edition + '.bps')).read_bytes()
                check(patch, row['patch_sha256'], edition + '.bps')
                rom = apply(patch, parent)
            check(rom, row['rom_sha256'], name + '.gba')
            coast.verify_atlas(rom, 0x110)
            elf = reference_elf(template, rom)
            check(elf, row['elf_sha256'], name + '.elf')
            (result / (name + '.gba')).write_bytes(rom)
            (result / (name + '.elf')).write_bytes(elf)
            print(edition, row['rom_sha256'])
        result.rename(output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='nova pasta para os dois pares GBA/ELF')
    parser.add_argument('--parents', type=Path, help='pasta com as duas edições do PR #150')
    parser.add_argument('--rebuild', action='store_true', help='recompila as contribuições sobre o #150')
    args = parser.parse_args()
    build_all(args.output, args.parents, args.rebuild)
