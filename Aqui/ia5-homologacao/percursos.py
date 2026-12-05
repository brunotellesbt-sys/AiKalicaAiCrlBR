"""Prepare coastal and inn batteries, or replay those same batteries on a candidate."""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'tools/hoenn'))
from validate_phione_daycare import DaycareRun

IA3 = ROOT / 'Aqui/provas-gen1-4/ia3'
COAST = ('01', '02', '03', '11', '21', '23', '25')
KEY = {'up': 64, 'down': 128, 'left': 32, 'right': 16}
REVERSE = {64: 128, 128: 64, 32: 16, 16: 32}
DELTA = {(0, -1): 64, (0, 1): 128, (-1, 0): 32, (1, 0): 16}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def position(run):
    return (*run.ns['location'](), *run.position())


def expected(run, node):
    name, x, y = node
    return (*run.ns['map_id'](name), x, y)


def stand(run, node):
    actual = position(run)
    if actual != expected(run, node):
        raise ValueError(f'Expected {node}, found {actual}')


def move(run, key, node):
    if not run.unlocked():
        advance_dialogue(run)
    target = expected(run, node)
    # Pulse a direction until one step begins. Release before the next step.
    for _ in range(45):
        run.frames(1, key)
        if position(run) == target:
            run.frames(24)
            stand(run, node)
            return
    run.picture('falha-movimento')
    raise ValueError(f'Could not move to {node}: {position(run)}, {run.callback()}, locked={run.read8(run.symbols["sLockFieldControls"])}')


def advance_dialogue(run):
    run.frames(80)
    for pages in range(60):
        if run.unlocked():
            return pages
        run.press()
    raise ValueError(f'Field controls stayed locked: {position(run)}, {run.callback()}')


def connection(source, origin, dest):
    maps = source / 'data/maps'
    dest_id = json.loads((maps / dest / 'map.json').read_bytes())['id']
    exits = json.loads((maps / origin / 'map.json').read_bytes())['connections']
    direction, = [item['direction'] for item in exits if item['map'] == dest_id]
    return KEY[direction]


def coastal_steps(source, row):
    origin, coast, sea = (row[field] for field in ('origem', 'passagem', 'mar'))
    points = row['pontos']
    start, end = (points[key]['posicao'] for key in ('origem', 'mar'))
    path = row['trajeto_na_passagem']
    assert [coast, *path[0]] == points['entrada']['posicao']
    assert [coast, *path[-1]] == points['saida']['posicao']
    steps = [(connection(source, origin, coast), start, [coast, *path[0]])]
    for (x, y), (nx, ny) in zip(path, path[1:]):
        steps.append((DELTA[nx - x, ny - y], [coast, x, y], [coast, nx, ny]))
    steps.append((connection(source, coast, sea), [coast, *path[-1]], end))
    return steps


def run_cases(args):
    save_root = args.saida if args.preparar else args.saves
    if digest(args.rom) != args.sha256:
        raise ValueError('ROM diferente do hash informado')
    if args.preparar:
        approved = json.loads((ROOT / 'Aqui/provas-ia2-gen1-4/integracao-ia1/conferencia.json').read_bytes())
        if args.sha256 != approved['roms_por_edicao_e_pr'][args.edicao]['151']:
            raise ValueError('As baterias de referência são gravadas na ROM do PR #151')
    args.saida.mkdir(parents=True, exist_ok=True)
    if args.preparar:
        with ZipFile(ROOT / f'mods/hoenn/frontier-dex-habitats/{args.edicao}.zip') as zipfile:
            seed = args.saida / 'frontier-origem.sav'
            seed.write_bytes(zipfile.read('trip-regular/frontier.sav'))
    run = DaycareRun(args.source, args.library, args.rom, args.saida)
    cases = []
    def begin(label, node, surf):
        battery = save_root / (label + '.sav')
        if args.preparar:
            run.cold(seed)
            run.ns['warp'](*node)
            run.ns['native']('SetPlayerAvatarTransitionFlags', 8 if surf else 1)
            run.frames(80)
            if run.ns['native']('GetPlayerTextSpeed') != 2:
                run.select_fast_text()
            stand(run, node)
            run.save(battery.name)
        run.cold(battery)
        stand(run, node)
        assert bool(run.read8(run.symbols['gPlayerAvatar']) & 8) == surf
        assert run.ns['native']('GetPlayerTextSpeed') == 2
        return dict(arquivo=battery.name, sha256=digest(battery), partida=node)
    try:
        with gzip.open(IA3 / 'recifes-frontier/percursos.json.gz') as stream:
            routes = json.load(stream)
        for suffix in COAST:
            coast = 'JourneyAtlasCoast' + suffix
            row, = [r for r in routes if (r['edicao'], r['versao'], r['periodo'], r['passagem'])
                    == (args.edicao, 'final', 'noite', coast)]
            steps = coastal_steps(args.source, row)
            record = begin('costa-' + suffix, steps[0][1], True)
            run.ns['native']('DisableWildEncounters', 1)
            for key, _, node in steps:
                move(run, key, node)
            record['mar'] = steps[-1][2]
            record['avancos_dialogo_no_mar'] = advance_dialogue(run)
            run.picture('mar-' + suffix)
            run.cold(run.save('mar-' + suffix + '.sav'))
            stand(run, record['mar'])
            run.ns['native']('DisableWildEncounters', 1)
            for key, node, _ in reversed(steps):
                move(run, REVERSE[key], node)
            record['retorno'] = steps[0][1]
            cases.append(record)
            print(args.edicao, record['arquivo'], flush=True)
        with (IA3 / 'pousadas-sevii/rotas.tsv').open() as stream:
            inns = [r for r in csv.DictReader(stream, delimiter='\t') if r['edicao'] == args.edicao]
        assert len(inns) == 7
        for index, inn in enumerate(inns, 1):
            record = begin(f'pousada-{index}', [inn['pousada'], 4, 6], False)
            target = [inn['exterior'], *map(int, inn['chegada'].split(','))]
            # A door warp starts on the step out of the threshold. Release
            # Down as soon as the interior changes so the arrival stays exact.
            origin = run.ns['location']()
            for _ in range(180):
                run.frames(1, KEY['down'])
                if run.ns['location']() != origin:
                    break
            run.frames(150)
            stand(run, target)
            record['cais'] = target
            cases.append(record)
            print(args.edicao, record['arquivo'], flush=True)
    finally:
        run.lib.stop()
    result = dict(edicao=args.edicao, rom_sha256=args.sha256, elf_sha256=digest(args.source/'pokeemerald.elf'),
                  modo='preparacao' if args.preparar else 'reteste', casos=cases)
    (args.saida / 'percursos.json').write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--edicao', choices=('Normal', 'Hard'), required=True)
    for name in ('source', 'rom', 'library', 'saida'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--sha256', required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--preparar', action='store_true')
    mode.add_argument('--saves', type=Path, help='Pasta com as baterias de referência para replay')
    run_cases(parser.parse_args())
