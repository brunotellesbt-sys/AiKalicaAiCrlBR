"""Stage the Gen 1–4 campaign on the approved Atlas distribution."""
import hashlib
import json
from pathlib import Path
from runpy import run_path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
PACKS = ROOT / 'mods/hoenn'
DIRECTORY = PACKS / 'gen1-4-atlas-campaign'
V12 = PACKS / 'gen1-4-surf-v12'
PAGES = PACKS / 'gen1-4-area-paginas'
V11 = PACKS / 'gen1-4-campaign-v11'
BIRTH = PACKS / 'gen1-4-birth-island'
DEOXYS = ROOT / 'Aqui/provas-gen1-4/ia4/deoxys'
EON = PACKS / 'gen1-4-eon-ticket'
NORMAN = PACKS / 'gen1-4-norman/completa'
WORKSHOP = PACKS / 'gen1-4-lavender-workshop'
LAVARIDGE = PACKS / 'gen1-4-lavaridge'
INTERIORS = ROOT / 'Aqui/integracao-ia1-pos-166/torre-e-ginasio.json'
TICKETS = ROOT / 'Aqui/ia5-camaras-e-treino/bilhetes'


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


def install_birth_island(parent, edition, installer):
    """The #190 delta includes Oldale. Applying #189 first would change the input."""
    row = json.loads((BIRTH / 'manifest.json').read_bytes())[edition]
    if hashlib.sha256(parent).hexdigest() != row['parent']:
        raise ValueError(f'Unexpected #188 parent for {edition}')
    patch = (BIRTH / f'Pokemon-Journey-Gen1-4-{edition}.bps').read_bytes()
    if hashlib.sha256(patch).hexdigest() != row['bps']:
        raise ValueError(f'Unexpected Birth Island BPS for {edition}')
    result = installer['apply'](patch, parent)
    if len(result) != len(parent) or hashlib.sha256(result).hexdigest() != row['target']:
        raise ValueError(f'Unexpected Birth Island cartridge for {edition}')

    hashes = json.loads((BIRTH / 'provas.json').read_bytes())[edition]
    native = (DEOXYS / edition / 'resultado.json').read_bytes()
    integration = (BIRTH / f'{edition}-integracao.json').read_bytes()
    if (hashlib.sha256(native).hexdigest() != hashes['deoxys_sha256']
            or hashlib.sha256(integration).hexdigest() != hashes['integracao_sha256']):
        raise ValueError(f'Unexpected ticket evidence for {edition}')
    game, tests = json.loads(native), json.loads(integration)
    if (game['edicao'] != edition or game['rom'] != row or tests['origem'] != row['parent']
            or tests['rom_sha256'] != row['target']):
        raise ValueError(f'Wrong cartridge in ticket evidence for {edition}')

    cases = game['migracao']
    expected = {'escada': 0, 'camara': 0, 'rusturf': 1, 'triangulo': 1, 'duplo': 2}
    if (set(cases) != set(expected)
            or any(len(cases[k]['deoxys']) != count or cases[k]['triangulo_disponivel'] != (count == 0)
                   for k, count in expected.items())
            or game['hoenn']['area'] != [198, 107] or game['hoenn']['viagem']['dex'] != 386
            or game['kanto']['fuga_e_nova_tentativa'] != [[26, 58], [36, 56]]
            or not game['bilhete']['nova_tentativa'] or not game['bilhete']['reparou_permissao']
            or not game['nocaute_hoenn']['reabriu']):
        raise ValueError(f'Incomplete Birth Island checks for {edition}')

    gifts = tests['oldale']
    received = dict(pendente=0, autorizado=True, quantidade=1)
    steps = tests['galactic']['19-recrutas']['etapas']
    concluded = tests['galactic']['galactic-concluida']['etapas']
    if (not game['eon']['aviso'] or game['eon']['apos_repetir'] != received
            or gifts['pendente']['inicio'] != dict(pendente=1, autorizado=False, quantidade=0)
            or not gifts['pendente']['bolso_cheio'] or gifts['pendente']['final'] != received
            or gifts['recebido']['inicio'] != received or gifts['recebido']['final'] != received
            or gifts['consumido_sem_item']['inicio'] != dict(pendente=0, autorizado=True, quantidade=0)
            or gifts['consumido_sem_item']['final'] != gifts['consumido_sem_item']['inicio']
            or [s['etapa'] for s in steps] != [4, 5, 6, 7] or [s['etapa'] for s in concluded] != [7]
            or any(s['sem_duas_de_hoenn'] or s['insignias'] != [8, 8, 0]
                   or s['aurora'] != int(s['etapa'] == 7) for s in steps + concluded)):
        raise ValueError(f'Incomplete Galactic and Oldale checks for {edition}')
    return result


def install_ticket_recovery(campaign, birth, edition, installer):
    """Compare the cumulative #188 patch with the incremental #191 release path."""
    if not __debug__:
        raise RuntimeError('Native ticket evidence requires Python assertions')
    row = json.loads((EON / 'recuperacao.json').read_bytes())[edition]
    if (hashlib.sha256(campaign).hexdigest() != row['parent_sha256']
            or hashlib.sha256(birth).hexdigest() != row['birth_sha256']):
        raise ValueError(f'Unexpected ticket recovery parent for {edition}')
    # This checks both patch digests, the 14 batteries and their native results.
    evidence = run_path(str(TICKETS / 'conferir.py'))
    evidence['check'](edition, {'Normal': 381, 'Hard': 380}[edition])
    delta = (EON / f'{edition}-apos-191.bps').read_bytes()
    cumulative = (EON / f'{edition}-recuperacao.bps').read_bytes()
    result = installer['apply'](delta, birth)
    if (len(result) != len(campaign) or hashlib.sha256(result).hexdigest() != row['rom_sha256']
            or installer['apply'](cumulative, campaign) != result):
        raise ValueError(f'Ticket recovery builds differ for {edition}')
    return result


def changed_bytes(parent, target):
    """Scan only differing pages of the two 32 MiB images byte by byte."""
    changes = {}
    for start in range(0, len(parent), 4096):
        page = target[start:start + 4096]
        if page != parent[start:start + 4096]:
            for i, value in enumerate(page, start):
                if value != parent[i]:
                    changes[i] = value
    return changes


def install_interiors(parent, edition, installer):
    """Apply all three patches independently to the same Eon recovery cartridge."""
    tower = json.loads((WORKSHOP / 'validation.json').read_bytes())[edition]['recovery']
    gym = json.loads((LAVARIDGE / 'manifest.json').read_bytes())[edition]
    actors = json.loads((NORMAN / 'validation.json').read_bytes())[edition]
    digest = hashlib.sha256(parent).hexdigest()
    changes = {}
    for path, base, checksum, target, count in (
            (WORKSHOP / tower['patch'], tower['parent'], tower['bps'], tower['target'], 84),
            (LAVARIDGE / f'{edition}-apos-192.bps', gym['parent'], gym['bps_192'], gym['target'], 91),
            (NORMAN / f'{edition}-apos-192.bps', actors['base_delta_sha256'],
             actors['delta_sha256'], actors['rom_sha256'], 30)):
        patch = path.read_bytes()
        if base != digest or hashlib.sha256(patch).hexdigest() != checksum:
            raise ValueError(f'Unexpected base or patch for {path}')
        separate = installer['apply'](patch, parent)
        if len(separate) != len(parent) or hashlib.sha256(separate).hexdigest() != target:
            raise ValueError(f'Unexpected build for {path}')
        delta = changed_bytes(parent, separate)
        if len(delta) != count or changes.keys() & delta.keys():
            raise ValueError(f'Overlapping or unexpected changes for {path.name}')
        changes.update(delta)
    rom = bytearray(parent)
    for offset, value in changes.items():
        rom[offset] = value
    proof = json.loads(INTERIORS.read_bytes())[edition]
    route = proof['lavender']['route']
    run = proof['lavaridge']
    expected = json.loads((NORMAN / 'lavaridge.json').read_bytes())[edition]
    if (hashlib.sha256(rom).hexdigest() != expected or proof['rom_sha256'] != expected
            or route['old'] != [35, 88, 21, 9] or route['free'] != [35, 88, 21, 10]
            or route['continue_inside'] != [84, 2, 8, 9] or route['back'] != route['old']
            or route['second'] != [35, 89, 18, 10] or route['first'] != [35, 88, 18, 9]
            or route['outside'] != [37, 4, 18, 7] or route['continue_outside'] != route['outside']
            or len(run['wells']) != 8 or run['after_continue'] != [True, True, True, 1]
            or run['save_continue'] != [[[4, 2], [3, 3]], [[4, 1], [13, 10]], [[0, 12], [5, 16]]]):
        raise ValueError(f'Incomplete Lavender and Lavaridge replay for {edition}')
    return bytes(rom)


def check_surf_saves(directory, edition, digest, archive_name):
    trips = json.loads((directory / 'native/percursos.json').read_bytes())[edition]
    routes = trips['trechos']
    if (trips['rom_sha256'] != digest
            or trips['geometria'] != 12 or set(routes) != {'paralela', 'largo', 'recife'}
            or sum(r['passos'] for r in routes.values()) != 280
            or sum(r['colisoes'] for r in routes.values()) != 7
            or any(len(r['fronteiras']) != 4 or r['bytes_flags_preservados'] != 872
                   or r['save_200'] == r['save_v12'] for r in routes.values())):
        raise ValueError(f'Incomplete Surf or save checks for {edition}')
    with ZipFile(directory / 'native' / archive_name) as archive:
        for route, row in routes.items():
            for version in ('200', 'v12'):
                battery = archive.read(f'{edition}-{route}-{version}.sav')
                if len(battery) != 131072 or hashlib.sha256(battery).hexdigest() != row[f'save_{version}']:
                    raise ValueError(f'Unexpected {edition} {route} battery for {version}')


def install_surf_v12(parent, edition, installer):
    """Apply the cumulative Surf + AREA patch only after proving the #200 campaign."""
    meta = json.loads((V12 / 'manifest.json').read_bytes())[edition]
    pages = json.loads((PAGES / 'manifest.json').read_bytes())[edition]
    digest = hashlib.sha256(parent).hexdigest()
    if (digest != meta['parent_sha256'] or digest != pages['parent_sha256']
            or hashlib.sha256((PAGES / f'{edition}.bps').read_bytes()).hexdigest() != pages['bps_sha256']
            or pages['rom_sha256'] != meta['pages_sha256']):
        raise ValueError(f'Unexpected paged AREA base or patch for {edition}')
    result = installer['checked_patch'](parent, V12, edition, meta)
    if (len(result) != len(parent)
            or hashlib.sha256(result[0x90495c:0x9098b4]).hexdigest() != meta['area_sha256']
            or hashlib.sha256((V12 / 'mapa.png').read_bytes()).hexdigest() != meta['chart_sha256']):
        raise ValueError(f'Unexpected cartridge, AREA or chart for {edition}')

    def evidence(name):
        row = json.loads((V12 / 'native' / f'{name}.json').read_bytes())[edition]
        if row['rom_sha256'] != meta['rom_sha256']:
            raise ValueError(f'Wrong {name} evidence for {edition}')
        return row

    legacy, lookup = evidence('legacy'), evidence('lookup')
    if (len(legacy['casos']) != 18 or set(legacy['atlas']) != {'mapa', 'pokedex'}
            or any(r['flags_preservadas'] != 872 for r in legacy['casos'].values())
            or len(lookup['removed']) != 8 or sum(lookup['removed'].values()) != 540
            or lookup['retained'] != 1448 or lookup['scenery'] != 577):
        raise ValueError(f'Incomplete Surf or migration checks for {edition}')
    check_surf_saves(V12, edition, meta['rom_sha256'], 'saves.zip')
    dex, field = evidence('pokedex'), evidence('field')
    if (dex['especies'] != 493 or dex['total'] != 975 or len(dex['entradas']) != 18
            or [(f['dex'], f['badges']) for f in field['sea465']] != [(456, 5), (457, 12)]
            or any(f['atlas'] != [178, 99] for f in field['sea465'])
            or {r['dex'] for r in field['darkrai']['legacy']} != {488, 491, 492}):
        raise ValueError(f'Incomplete encounters or AREA evidence for {edition}')
    for species in ('456', '457'):
        points = dex['entradas'][species]
        if (points['paginas'] != [32, 32, 32, 32, 2] or points['centros_conferidos'] != 130
                or points['passos_zoom'] != 260 or points['registro_99'] != [24417, 178, 99]):
            raise ValueError(f'Incorrect AREA pagination for {edition} #{species}')
    return result


def install_rods_and_homes(parent, edition, installer):
    """Verify the combined #204 + #206 delta against the tested #205 cartridge."""
    directory = PACKS / 'gen1-4-varas-sevii'
    houses = PACKS / 'gen1-4-sevii-homes'
    meta = json.loads((directory / 'manifest.json').read_bytes())[edition]
    reference = json.loads((houses / 'surf.json').read_bytes())[edition]['both']
    patch = (directory / f'{edition}.bps').read_bytes()
    if (hashlib.sha256(parent).hexdigest() != meta['parent_sha256']
            or hashlib.sha256(patch).hexdigest() != meta['bps_sha256']):
        raise ValueError(f'Unexpected fishing and Sevii base or patch for {edition}')
    result = installer['apply'](patch, parent)
    if (len(result) != len(parent) or hashlib.sha256(result).hexdigest() != meta['rom_sha256']
            or meta['rom_sha256'] != reference['target']):
        raise ValueError(f'Unexpected fishing and Sevii cartridge for {edition}')

    # Reverse just the four fishing events and compare with the independent homes-only fix.
    entries = (0x2A08DC, 0x359DA3, 0x2DC523, 0x369D3F)
    rod_bytes = {entry + i for entry in entries for i in range(5)}
    rod_bytes.update(range(0x1FE7F10, 0x1FE7FD0))
    homes_only = bytearray(result)
    for offset in rod_bytes:
        homes_only[offset] = parent[offset]
    if (len(changed_bytes(parent, result)) != 226
            or homes_only != run_path(str(houses / 'build.py'))['fix'](parent)):
        raise ValueError(f'Changes outside fishing events or Sevii doors for {edition}')
    check_surf_saves(directory, edition, meta['rom_sha256'], 'surf.zip')
    proof = run_path(str(ROOT / 'Aqui/ia5-camaras-e-treino/varas/conferir.py'))
    with ZipFile(directory / 'native/saves.zip') as archive:
        proof['verify'](archive, edition, v12=True)
    return result


def build_port_campaign(edition, row, installer, size):
    """Rebuild the exact #243 cartridge used by the port recordings, before Moon-Dream."""
    name = f'Pokemon-Journey-Gen1-4-{edition}.gba'
    parent = installer['install']((PACKS / 'versions' / name).read_bytes(), integrated=True)
    if hashlib.sha256(parent).hexdigest() != row['joint_sha256']:
        raise ValueError(f'Unexpected campaign for {edition}')
    result = installer['checked_patch'](parent, DIRECTORY, edition, row)
    if len(result) != size:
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
    campaign = install_v11(result, edition, installer)
    birth = install_birth_island(campaign, edition, installer)
    recovered = install_ticket_recovery(campaign, birth, edition, installer)
    interiors = install_interiors(recovered, edition, installer)
    surf = install_surf_v12(interiors, edition, installer)
    sevii = install_rods_and_homes(surf, edition, installer)
    joint = run_path(str(PACKS / 'gen1-4-fachadas-tutor/check.py'))
    beaches = joint['install'](sevii, edition, installer['apply'])
    halls = run_path(str(PACKS / 'gen1-4-escadas-ligas/check.py'))
    league = halls['install'](beaches, edition, installer['apply'])
    rivals = run_path(str(PACKS / 'gen1-4-rivais-golpes/montar_rivais.py'))
    progression = rivals['install'](league, edition)
    moves = run_path(str(PACKS / 'gen1-4-golpes-iniciais/iniciais.py'))
    initial = moves['install'](progression, edition)
    shore = run_path(str(PACKS / 'gen1-4-curvas-praia/curvas.py'))
    coast = shore['install'](initial, edition)
    manual = run_path(str(PACKS / 'gen1-4-golpes-manuais/montar.py'))
    trainers = manual['install'](coast, edition)
    frames = run_path(str(PACKS / 'gen1-4-npc-117/quadros.py'))
    npcs = frames['install'](trainers, edition)
    ports = run_path(str(PACKS / 'gen1-4-chamada-portos/montar.py'))
    return ports['install'](npcs, edition)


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
        called = build_port_campaign(edition, row, installer, len(atlas))
        moon = run_path(str(PACKS / 'gen1-4-lavender-lunar/check.py'))
        lunar = moon['install'](called, edition, installer['apply'])
        silph = run_path(str(PACKS / 'gen1-4-ocupacao-silph/montar.py'))
        occupied = silph['install'](lunar, edition)
        plans = run_path(str(PACKS / 'gen1-4-plantas/montar_plantas.py'))
        gyms = plans['install'](occupied, edition)
        coast_repairs = run_path(str(PACKS / 'gen1-4-pallet-rota115/montar.py'))
        repaired = coast_repairs['install'](gyms, edition)
        scenes = run_path(str(PACKS / 'gen1-4-rival-torre/montar.py'))
        tower = scenes['install'](repaired, edition)
        nicolas = run_path(str(PACKS / 'gen1-4-nicolas/montar.py'))
        slam = nicolas['install'](tower, edition)
        coast = run_path(str(PACKS / 'gen1-4-costa-234/montar.py'))
        coast_rom = coast['install'](slam, edition)
        fallarbor = run_path(str(PACKS / 'gen1-4-fallarbor/montar.py'))
        town = fallarbor['install'](coast_rom, edition)
        lavender = run_path(str(PACKS / 'gen1-4-lavender-norte/montar.py'))
        north = lavender['install'](town, edition)
        coast_returns = run_path(str(PACKS / 'gen1-4-recuo/montar.py'))
        recuo = coast_returns['install'](north, edition)
        card = run_path(str(PACKS / 'gen1-4-estojo/montar.py'))
        badges = card['install'](recuo, edition)
        estuary = run_path(str(PACKS / 'gen1-4-foz/montar.py'))
        mouth = estuary['install'](badges, edition)
        camera = run_path(str(PACKS / 'gen1-4-camera-114/montar.py'))
        outputs[name] = camera['install'](mouth, edition)
        if outputs[name] != (ROOT / 'roms' / name).read_bytes():
            raise ValueError(f'Atualize roms/{name} com a mesma montagem do player')
    profiles = profiles.copy()
    for name, rom in outputs.items():
        (games / name).write_bytes(rom)
        profiles[name] = {**profiles[name], 'rom_sha256': hashlib.sha256(rom).hexdigest()}
    return profiles
