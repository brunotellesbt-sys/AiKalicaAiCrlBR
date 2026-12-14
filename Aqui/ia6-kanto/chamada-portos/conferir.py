"""Offline audit of #238, including real batteries, earlier controls and battles."""
from pathlib import Path
from zipfile import ZipFile
import argparse
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent/'portos-228'))
from conferir_revanche import CAMPAIGN, ORDERS, MOVES, verify_case, digest, sections, party
from conferir_portos import CASES, route

SITES = ('16-lavender', '16-vermilion', '16-one', '16-slateport')
HEROES = ('RED', 'LEAF', 'BRENDAN', 'MAY')


def calls(ed, manifest):
    with ZipFile(HERE/f'visitas-{ed}.zip') as z, ZipFile(
            HERE.parents[1]/f'integracao-ia1-pos-210/provas/aberturas-{ed}.zip') as seeds:
        for home in ('02','18'):
            for hero in range(1,5):
                root = f'perfis/{home}-{hero}/'
                run = json.loads(z.read(root+'record.json'))
                assert run['seed'] == digest(seeds.read(f'{home}/{hero}.sav'))
                assert (run['home'],run['hero'],run['edition']) == (home,hero,ed)
                assert run['rom'] == manifest['rom_sha256']
                assert run['rival'] == HEROES[2*int(home == '02') + hero%2]
                state = run['state']
                assert state['insignias'] == [0,0,0] and state['protagonista'] == hero and state['texto'] == 2
                assert [v['site'] for v in run['visits']] == [*SITES, SITES[0]]
                for i, v in enumerate(run['visits']):
                    name = v['site']
                    a, b, c = v['delta']
                    assert max(a,c) <= 4 and b >= 9
                    if i == 4:
                        continue
                    required = {'chegada','balcao','chamada','sem-chamar','visita','partida','retorno'}
                    if i == (hero-2)%4:
                        required |= {'continue','reaberto','livre'}
                        save = z.read(root+name+'.sav')
                        assert digest(save) == v['save']
                        assert sections(save)[1][0][0x9a:0x9c] == bytes(2)
                    assert set(v['images']) == required
                    for step, img in v['images'].items():
                        raw = z.read(root+name+'-'+step+'.png')
                        assert digest(raw) == img['sha256'] and raw[:8] == b'\x89PNG\r\n\x1a\n'
                        if (home,hero) == ('02',2) and step in ('balcao','visita','retorno'):
                            assert raw == (HERE/ed/img['arquivo']).read_bytes()
        old = json.loads(z.read('legado/old.json'))
        assert [r['place'] for r in old] == list(SITES)
        original = json.loads((ROOT/'mods/hoenn/gen1-4-golpes-manuais/manifest.json').read_bytes())
        for r in old:
            assert r['old'] == original[ed]['rom_sha256'] and r['new'] == manifest['rom_sha256']
            prefix = 'legado/'+r['place']+'-'
            before, after = (z.read(prefix+k+'.sav') for k in ('230','novo'))
            assert (digest(before),digest(after)) == (r['input'],r['after'])
            gen, first, _ = sections(before)
            later, last, previous = sections(after)
            assert later == gen+1 and first == previous
            assert first[0][0x9a:0x9c] == last[0][0x9a:0x9c] == bytes(2)
            for step in ('antes','duplicado','depois','chamada','visita','saida','continue'):
                assert z.read(prefix+step+'.png').startswith(b'\x89PNG')


def scenes(ed, manifest):
    with ZipFile(HERE/f'cenas-{ed}.zip') as z, ZipFile(HERE/f'visitas-{ed}.zip') as visits:
        for home in ('02','18'):
            for hero in range(1,5):
                key = f'{home}-{hero}'
                folder = f'nativas/{key}/'
                run = json.loads(z.read(folder+'scenes.json'))
                save = visits.read(f'perfis/{key}/{SITES[(hero-2)%4]}.sav')
                assert run['save'] == digest(save) and run['rom'] == manifest['rom_sha256']
                assert set(run['scenes']) == {'rustboro','lavaridge','route119','cerulean','tower',
                                             'four','route22','silph','pallet','route107','route19'}
                for name, row in run['scenes'].items():
                    assert 0x3efd not in row['objects'].values()
                    assert row['present'] == (str(row['local']) in row['objects'])
                    assert digest(z.read(folder+name+'.png')) == row['sha256']
        # Saffron evidence documents the open defect, without imposing it on future builds.
        logs = json.loads(z.read('saffron/registro.json'))
        assert len(logs) == 8 and {r['badges'][1] for r in logs} == {0,1,5,6}
        for row in logs:
            assert row['rom'] == manifest['rom_sha256']
            assert [s for s,_ in row['scenes']] == ['rua','5f','11f']
            for name, _ in row['scenes']:
                filename = row['name'].replace('/','_')+'-'+name+'.png'
                assert z.read('saffron/'+filename).startswith(b'\x89PNG')


    with ZipFile(HERE/f'entrada-{ed}.zip') as z:
        rows = json.loads(z.read('entrada.json'))
        assert len({row['name'] for row in rows}) == len(rows) == 12
        for row in rows:
            assert row['rom'] == manifest['rom_sha256']
            assert row['before']['texto'] == 2 and row['free']
            for step in ('aproximacao', 'porta'):
                path = row['name'].replace('/','_')+'-'+step+'.png'
                assert z.read(path).startswith(b'\x89PNG')


def battles(ed, rom, manifest):
    with ZipFile(MOVES / f'{ed}.zip') as base:
        cases = json.loads(gzip.decompress(base.read('base.json.gz')))['cases']
    with ZipFile(HERE/f'serie-{ed}.zip') as z:
        proof = json.loads(z.read('mgba.json'))
        assert proof['rom'] == manifest['rom_sha256'] and set(proof['cases']) == set(CASES)
        ref = {t:party(bytes.fromhex(raw)) for level,t,raw in cases if level == 40}
        assert sum(route(z, hero, rows, rom, ref) for hero,rows in proof['cases'].items()) == 44
    with ZipFile(CAMPAIGN/f'{ed}.zip') as campaign, ZipFile(HERE/f'portas-{ed}.zip') as z:
        proof = json.loads(z.read('mgba.json'))
        assert proof['rom'] == manifest['rom_sha256']
        jobs = {f'{o}{s+1}': (o,s) for o in ORDERS for s in range(4)}
        assert set(proof['cases']) == set(jobs)
        ref = {t:party(bytes.fromhex(raw)) for level,t,raw in cases if level == 5}
        assert sum(verify_case(z, proof['cases'][key], campaign, o, s, rom, ref)
                   for key,(o,s) in jobs.items()) == 58


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Execute sem -O.')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--roms', type=Path, default=ROOT/'roms')
    folder = p.parse_args().roms
    data = json.loads((ROOT/'mods/hoenn/gen1-4-chamada-portos/manifest.json').read_bytes())
    for ed in ('Normal','Hard'):
        rom = (folder/f'Pokemon-Journey-Gen1-4-{ed}.gba').read_bytes()
        assert digest(rom) == data[ed]['rom_sha256'], 'Use o par da chamada nos portos.'
        calls(ed, data[ed])
        scenes(ed, data[ed])
        battles(ed, rom, data[ed])
        print(ed, '· 40 visitas, 4 migrações, 38 duelos, 16 revisitas e 50 verificações de porta')
