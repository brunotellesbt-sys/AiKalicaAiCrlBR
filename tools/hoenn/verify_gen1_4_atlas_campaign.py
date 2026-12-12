"""Stage the Gen 1–4 campaign on the approved Atlas distribution."""
import hashlib
import json
from pathlib import Path
from runpy import run_path

ROOT = Path(__file__).resolve().parents[2]
PACKS = ROOT / 'mods/hoenn'
DIRECTORY = PACKS / 'gen1-4-atlas-campaign'
V11 = PACKS / 'gen1-4-campaign-v11'


def install_v11(parent, edition, installer):
    row = json.loads((V11 / 'validation.json').read_bytes())[edition]
    if hashlib.sha256(parent).hexdigest() != row['parent_sha256']:
        raise ValueError(f'Unexpected #161 parent for {edition}')
    result = installer['checked_patch'](parent, V11, edition, row)
    evidence = (V11 / f'{edition}-native.json').read_bytes()
    if hashlib.sha256(evidence).hexdigest() != row['native_sha256']:
        raise ValueError(f'Unexpected v11 evidence for {edition}')
    tests = json.loads(evidence)
    if len(result) != len(parent) or any(r['rom_sha256'] != row['rom_sha256'] for r in tests.values()):
        raise ValueError(f'Inconsistent v11 cartridge or evidence for {edition}')
    saves = tests['saves']['casos']
    coast = tests['campo']
    area = tests['area']
    rooms = tests['interiores']
    if (len(saves) != 18 or any(r['flags_preservadas'] != 872 or r['antes'] == r['depois'] for r in saves.values())
            or len(coast['barreiras']) != 3 or len(coast['nadadores']) != 3
            or coast['corredor_sul']['passos'] != 336 or len(coast['porto']) != 2
            or len(tests['rotas']['barriers']) != 9 or len(tests['rotas']['crossings']) != 8
            or len(tests['portos']['casos']) != 8 or len(tests['ilha']['ilha']) != 2
            or tests['ilha']['mapas'] != 2047 or tests['ilha']['terrenos_alterados']
            or set(tests['atlas']['telas']) != {'mapa', 'pokedex'}):
        raise ValueError(f'Incomplete v11 coastal tests for {edition}')
    if (area['base'] != row['campaign_183_sha256'] or set(area['area']) != {'320', '321'}
            or any(len(p['depois']) != 29 or [75, 60] not in p['depois'] for p in area['area'].values())
            or [p['insignias_regionais'] for p in area['surf']] != [0, 6, 12]
            or {p['especie'] for p in area['surf']} != {320, 321}
            or set(area['camaras']) != {'385', '485', '488', '491', '492'}
            or len(area['capturas']) != 6 or len(area['retomadas']) != 6 or len(area['ilhas']) != 2
            or rooms['parent_sha256'] != row['campaign_183_sha256']
            or sum(rooms['terrain_checked'].values()) != 2352 or len(rooms['legacy']) != 3
            or [[p['dex'] for p in path['captures']] for path in rooms['paths']] != [[488, 491], [491, 488], [492]]):
        raise ValueError(f'Incomplete v11 encounter tests for {edition}')
    if (sum(r['loaded_tiles_after_both_continues'] for r in tests['camaras']['cases']) != 1295
            or tests['ivs']['offspring_after_continue']['species'] != 489
            or [r['insignias'] for r in tests['ginasios']['casos']] != [6, 10, 14, 17]
            or not tests['campanha']['save_174_recuperado']
            or tests['campanha']['porygon_depois_do_continue'] != 2
            or tests['campanha']['good_rod_depois_do_continue'] != 1
            or not tests['matt']['gym_after_escape_hides_grunts']):
        raise ValueError(f'Incomplete v11 campaign tests for {edition}')
    return result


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
        outputs[name] = install_v11(result, edition, installer)
    profiles = profiles.copy()
    for name, rom in outputs.items():
        (games / name).write_bytes(rom)
        profiles[name] = {**profiles[name], 'rom_sha256': hashlib.sha256(rom).hexdigest()}
    return profiles
