"""Cross the 90 assigned IDs with native map headers, event scripts and saved journeys."""
import argparse
from collections import Counter
import csv
import gzip
import json
from pathlib import Path
import struct
import sys

from gravar import GROUPS, HERE, LODGES, ROOT, edition_digest, read_rows
from auditar_rom import index

sys.path.insert(0,str(ROOT/'tools/hoenn'))
from atlas_surf_source import Source


def check_tide(rom, low, high):
    def ptr(at):
        return struct.unpack_from('<I',rom,at)[0] - 0x08000000

    def header(identity):
        g,n = divmod(identity,256)
        return ptr(ptr(GROUPS+4*g)+4*n)

    low,high = header(low),header(high)
    at = ptr(low+8)
    while rom[at] and rom[at] != 3:
        at += 5
    assert rom[at] == 3
    code = ptr(at+1)
    if rom[code:code+3] == bytes.fromhex('25 d5 00'):
        code += 3
    assert rom[code:code+5] == bytes.fromhex('2b 90 0b 06 01') and rom[code+9] == 5
    for jump,head in ((5,high),(10,low)):
        target = ptr(code+jump)
        assert rom[target:target+4] == b'\xa7'+rom[head+18:head+20]+b'\x02'


def audit(source, edition, rom):
    digest = edition_digest(edition,rom)
    registry = read_rows(HERE.parent/'fechamento/registro.tsv')
    maps = index(rom,registry,GROUPS)
    historical = json.loads(gzip.decompress((HERE.parent/'fechamento/percursos-154-corrigida.json.gz').read_bytes()))
    journeys = {p['map']:t['case'] for t in historical[edition]['rotas'] for p in t['points']
                if p['stage']=='destino' and t['points'][0]['map']==t['points'][-1]['map']}
    assigned = [r for r in read_rows(ROOT/'Aqui/redistribuicao-mapas-gen1-4.tsv') if r['responsavel_atual']=='IA 3']
    ids = {r['map_id'] for r in assigned}
    previous = {r['map_id'] for r in read_rows(HERE.parent/'fechamento/fila.tsv')}
    assert len(ids)==len(assigned)==90 and len(previous)==944 and ids.isdisjoint(previous)
    report = json.loads((HERE/(edition+'.json')).read_bytes())
    assert report['rom_sha256']==digest
    inbound = Counter()
    for identity,(_,links,doors,_) in maps.items():
        for target in [(g,n) for _,_,g,n in links] + [(g,n) for _,_,_,_,n,g in doors]:
            if identity!=target:
                inbound[target]+=1
    def evidence(stem):
        item = json.loads((HERE/f'{stem}-{edition}.json').read_bytes())
        assert item['edition']==edition and item['rom_sha256']==digest
        return item
    doors_by_id = {row['map_id']:row for row in evidence('portas')['results']}
    storage = evidence('deposito')
    tides = evidence('mares')['phases']
    assert set(tides)=={'alta','baixa'}
    result = []
    for r in assigned:
        name = source.by_id[r['map_id']]
        assert source.maps[name]['layout']==r['layout']
        loc = divmod(source.identities[name],256)
        sha,links,doors,_ = maps[loc]
        status,reference = 'percurso marítimo pendente',''
        if name in LODGES:
            obs = report['cases'][name]
            assert not inbound[loc] and obs['returned']==obs['exit_xy']
            status,reference = 'Continue e retorno pelo cais',obs['quay']+' / '+obs['terminal']
        elif name in ('BirthIsland_Exterior','NavelRock_Exterior'):
            status,reference = 'ida e volta na base histórica #154',journeys[name]
        elif name=='AquaHideout_B2F':
            matt=json.loads((ROOT/f'mods/hoenn/gen1-4-atlas-campaign/{edition}-native.json').read_bytes())['matt']['corrigida']
            assert matt['rom_sha256']==digest and matt['actors_on_revisit']==[255]
            status,reference='revisita de Matt comprovada; acesso marítimo pendente','#161'
        elif name.startswith('ShoalCave_HighTide'):
            low=name.replace('HighTide','LowTide')
            check_tide(rom,source.identities[low],source.identities[name])
            status,reference='layout de maré alta; percurso pendente',low
        elif name.startswith('AquaHideout_UnusedRubyMap'):
            assert not (inbound[loc] or doors or links)
            status='sem entrada ou saída fixa; eventos dinâmicos pendentes'
        door = doors_by_id.get(r['map_id'])
        if door and door['status']=='percurso':
            assert tuple(door['indices'])==loc
            status = 'porta percorrida nos dois sentidos'
            reference = reference or 'portas'
            if name=='AquaHideout_B2F':
                reference='Matt #161'
        if name=='AbandonedShip_Room_B1F':
            assert storage['continued_at'][:2]==list(loc) and storage['locked_at']==storage['returned_to']
            status,reference='porta, chave, SAVE e Continue','deposito'
        if name.startswith('ShoalCave_HighTide'):
            room='entrada' if name.endswith('EntranceRoom') else 'interior'
            assert tides['alta'][room]['high'] and not tides['baixa'][room]['high']
            status,reference='travessia nas duas marés',low
        if name.startswith('AquaHideout_UnusedRubyMap'):
            row=source.maps[name]
            assert all(not row[k] for k in ('object_events','bg_events','coord_events','warp_events','connections'))
            assert source.read(f'data/maps/{name}/scripts.inc').decode().split()==[name+'_MapScripts::','.byte','0']
            status,reference='sem entrada fixa ou evento local','mapa reservado'
        result.append((r['map_id'],name,*loc,r['layout'],inbound[loc],len(doors),len(links),sha,status,reference))
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('source','normal','hard','output'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    source=Source(args.source)
    rows=audit(source,'Normal',args.normal.read_bytes())
    if rows!=audit(source,'Hard',args.hard.read_bytes()):
        raise ValueError('Map observations differ by edition')
    with args.output.open('w') as f:
        writer=csv.writer(f,delimiter='\t',lineterminator='\n')
        writer.writerow('map_id mapa grupo numero layout entradas_fixas_externas warps conexoes terreno_sha256 situacao referencia'.split())
        writer.writerows(rows)
