"""Stage the Gen 1–4 campaign on the approved Atlas distribution."""
import hashlib
import json
from pathlib import Path
from runpy import run_path

ROOT = Path(__file__).resolve().parents[2]
PACKS = ROOT / 'mods/hoenn'
DIRECTORY = PACKS / 'gen1-4-atlas-campaign'


def stage(games, profiles):
    installer = run_path(str(PACKS / 'porygon-prayer/install.py'))
    manifest = json.loads((DIRECTORY / 'validation.json').read_bytes())['editions']
    if set(manifest) != {'Normal', 'Hard'}:
        raise ValueError('Expected both Gen 1–4 editions')
    outputs = {}
    for edition, row in manifest.items():
        name = f'Pokemon-Journey-Gen1-4-{edition}.gba'
        atlas = (games / name).read_bytes()
        if hashlib.sha256(atlas).hexdigest() != row['atlas_sha256'] or profiles[name]['rom_sha256'] != row['atlas_sha256']:
            raise ValueError(f'Unexpected staged Atlas for {edition}')
        parent = installer['install']((ROOT / 'roms' / name).read_bytes(), integrated=True)
        if hashlib.sha256(parent).hexdigest() != row['joint_sha256']:
            raise ValueError(f'Unexpected campaign for {edition}')
        result = installer['checked_patch'](parent, DIRECTORY, edition, row)
        if len(result) != len(atlas):
            raise ValueError(f'Unexpected cartridge size for {edition}')
        evidence = (DIRECTORY / f'{edition}-native.json').read_bytes()
        if hashlib.sha256(evidence).hexdigest() != row['native_sha256']:
            raise ValueError(f'Unexpected native evidence for {edition}')
        native = json.loads(evidence)
        if (native['rom_sha256'] != row['rom_sha256'] or len(native['crossings']) != 8
                or len(native['barriers']) != 9 or set(native['saves']) != {'A', 'B', 'E'}
                or native['matt']['corrigida']['rom_sha256'] != row['rom_sha256']
                or not native['matt']['corrigida']['gym_before_escape_keeps_grunts']
                or not native['matt']['corrigida']['gym_after_escape_hides_grunts']
                or any(case['rom_sha256'] != row['rom_sha256'] for case in native['porygon'].values())):
            raise ValueError(f'Incomplete native validation for {edition}')
        outputs[name] = result
    profiles = profiles.copy()
    for name, rom in outputs.items():
        (games / name).write_bytes(rom)
        profiles[name] = {**profiles[name], 'rom_sha256': hashlib.sha256(rom).hexdigest()}
    return profiles
