"""Reproduce the two Gen 1–4 cartridges and ELF files on the merged #154 ROMs."""
import argparse
from hashlib import sha256
from importlib import import_module
import json
from pathlib import Path
import sys
import tempfile

from elf import TEMPLATE, reference_elf

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'tools'), str(ROOT / 'tools/hoenn')]
from unova.bps import apply
from verify_persistent_avatar import verify as prepare_avatars
from prepare_gen1_4_postgame_repairs import LAYOUTS

campaign = import_module('mods.hoenn.avatar-coast-campaign.build')
chapter = import_module('mods.hoenn.porygon-prayer.build')


def check(data, expected, label):
    if sha256(data).hexdigest() != expected:
        raise ValueError(f'SHA-256 divergente em {label}')


def build_all(output, parents=None, rebuild=False):
    manifest = json.loads((HERE / 'validation.json').read_bytes())
    template = TEMPLATE.read_bytes()
    check(template, manifest['symbols_sha256'], TEMPLATE.name)
    scope = json.loads((campaign.HERE / 'validation.json').read_bytes())['editions']
    if output.exists():
        raise FileExistsError(f'Escolha uma pasta nova para a saída: {output}')
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as scratch:
        work = Path(scratch)
        if parents is None:
            prepare_avatars(work / 'avatar')
        result = work / 'result'
        result.mkdir()
        for edition, row in manifest['editions'].items():
            name = f'Pokemon-Journey-Gen1-4-{edition}'
            if parents is None:
                avatar = (work / 'avatar' / (name + '.gba')).read_bytes()
                check(avatar, scope[edition]['parent_sha256'], name + ' #150')
                patch = (campaign.HERE / (edition + '.bps')).read_bytes()
                check(patch, scope[edition]['patch_sha256'], name + ' patch #154')
                parent = apply(patch, avatar)
            else:
                parent = (parents / (name + '.gba')).read_bytes()
            check(parent, scope[edition]['rom_sha256'], name + ' #154')
            check(parent, row['parent_sha256'], name + ' base do capítulo')
            if rebuild:
                rom, _ = chapter.build_on_layout(parent, LAYOUTS['avatar-coast'].map_groups)
            else:
                patch = (HERE / (edition + '.bps')).read_bytes()
                check(patch, row['patch_sha256'], edition + '.bps')
                rom = apply(patch, parent)
            check(rom, row['rom_sha256'], name + '.gba')
            campaign.coast.verify_atlas(rom, campaign.AVATAR_SHIFT)
            elf = reference_elf(template, rom)
            check(elf, row['elf_sha256'], name + '.elf')
            (result / (name + '.gba')).write_bytes(rom)
            (result / (name + '.elf')).write_bytes(elf)
            print(edition, row['rom_sha256'])
        result.rename(output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='pasta nova para os dois pares GBA/ELF')
    parser.add_argument('--parents', type=Path, help='pasta com as duas edições do PR #154')
    parser.add_argument('--rebuild', action='store_true', help='remontar o capítulo com as ferramentas GNU')
    args = parser.parse_args()
    build_all(args.output, args.parents, args.rebuild)
